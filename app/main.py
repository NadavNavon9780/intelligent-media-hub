from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
import shutil
import os
import uuid
from typing import Optional
import json
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import glob

from app.services.factory import ProcessorFactory
from app.models.database import SessionLocal, MediaItem

app = FastAPI(title="Intelligent Media Hub")

# CORS Configuration for the frontend client
origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static directory for serving processed media files
app.mount("/data", StaticFiles(directory="data"), name="data")


def get_db():
    """
    Dependency generator for database sessions.
    Ensures safe creation and teardown of connections per HTTP request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def process_media_background(item_id: int, file_extension: str, file_path: str):
    """
    CPU-bound ML processing executed in a background thread pool.
    This prevents blocking FastAPI's main asynchronous event loop.
    """
    # Initialize a distinct database session for the background thread
    db = SessionLocal()
    try:
        processor = ProcessorFactory.get_processor(file_extension, file_path)
        ml_results = processor.process()

        # Update the database record with the inference results
        db_item = db.query(MediaItem).filter(MediaItem.id == item_id).first()
        if db_item:
            db_item.media_type = ml_results.get("type")
            db_item.results = json.dumps(ml_results)
            db_item.status = "completed"
            db.commit()

    except Exception as e:
        # Graceful failure handling and state transition
        db_item = db.query(MediaItem).filter(MediaItem.id == item_id).first()
        if db_item:
            db_item.status = "failed"
            db_item.results = json.dumps({"error": str(e)})
            db.commit()
    finally:
        db.close()


@app.post("/upload")
async def upload_media(
        background_tasks: BackgroundTasks,
        file: UploadFile = File(...),
        db: Session = Depends(get_db)
):
    """
    Handles file ingestion via fast I/O, creates a pending database record,
    and delegates the heavy CPU processing to a background task.
    """
    file_extension = os.path.splitext(file.filename)[1]
    unique_name = f"{uuid.uuid4()}{file_extension}"
    temp_path = f"data/{unique_name}"
    os.makedirs("data", exist_ok=True)

    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    db_item = MediaItem(
        filename=file.filename,
        file_path=temp_path,
        status="processing"
    )
    db.add(db_item)
    db.commit()
    db.refresh(db_item)

    background_tasks.add_task(
        process_media_background,
        item_id=db_item.id,
        file_extension=file_extension,
        file_path=temp_path
    )

    return {"message": "Upload received. Processing in background.", "id": db_item.id}


@app.get("/history")
async def get_history(
        media_type: Optional[str] = None,
        skip: int = 0,
        limit: int = 12,
        db: Session = Depends(get_db)
):
    """
    Retrieves paginated historical processing records.
    """
    query = db.query(MediaItem)
    if media_type:
        query = query.filter(MediaItem.media_type == media_type)

    total_count = query.count()

    # Apply descending order and pagination constraints
    items = query.order_by(MediaItem.created_at.desc()).offset(skip).limit(limit).all()

    response_data = []
    for item in items:
        item_dict = {
            "id": item.id,
            "filename": item.filename,
            "file_path": item.file_path,
            "media_type": item.media_type,
            "created_at": item.created_at,
            "status": item.status,
            # Deserialize the JSON string stored in the database
            "results": json.loads(item.results) if item.results else None
        }
        response_data.append(item_dict)

    return {
        "total": total_count,
        "page": (skip // limit) + 1,
        "items": response_data
    }


@app.delete("/clear-history")
async def clear_history(db: Session = Depends(get_db)):
    """
    Wipes the database and performs targeted file system cleanup.
    """
    try:
        db.query(MediaItem).delete()
        db.commit()

        # Iterate and remove individual files to prevent locking issues
        if os.path.exists("data"):
            files = glob.glob('data/*')
            for f in files:
                try:
                    if os.path.isfile(f):
                        os.remove(f)
                except Exception as e:
                    print(f"Error deleting file {f}: {e}")

        return {"status": "success", "message": "History cleared"}

    except Exception as e:
        db.rollback()
        print(f"CRITICAL ERROR during clear-history: {str(e)}")
        raise HTTPException(status_code=500, detail=f"System error: {str(e)}")
