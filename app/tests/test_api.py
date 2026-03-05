import os
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


# existing history tests...
def test_get_history_status_code():
    response = client.get("/history")
    assert response.status_code == 200


def test_get_history_pagination_structure():
    response = client.get("/history?skip=0&limit=5")
    data = response.json()
    assert "total" in data
    assert "items" in data


def test_upload_without_file_fails():
    response = client.post("/upload")
    assert response.status_code == 422


# --- THE PROFESSIONAL MOCK TEST ---

# @patch intercepts the function path string and replaces it with a Mock object
@patch("app.main.ProcessorFactory.get_processor")
def test_upload_media_with_mocked_ml(mock_get_processor):
    """
    Test that the upload endpoint correctly saves the file and database record,
    WITHOUT actually running the heavy Hugging Face ML models.
    """

    # 1. ARRANGE: Set up the "Stunt Double"
    # We create a fake processor that instantly returns a predefined dictionary.
    fake_processor = MagicMock()
    fake_processor.process.return_value = {
        "type": "audio",
        "summary": "This is a hardcoded fake transcription for testing.",
        "file_size": 1024
    }

    # We tell our intercepted Factory to return our fake processor
    mock_get_processor.return_value = fake_processor

    # Create a tiny dummy file to upload
    dummy_filename = "test_dummy.wav"
    with open(dummy_filename, "wb") as f:
        f.write(b"fake audio data")

    # 2. ACT: Send the request to FastAPI
    with open(dummy_filename, "rb") as f:
        response = client.post(
            "/upload",
            files={"file": (dummy_filename, f, "audio/wav")}
        )

    # Clean up the dummy file from the Mac Pro's hard drive
    os.remove(dummy_filename)

    # 3. ASSERT: Verify the API behaved correctly
    assert response.status_code == 200
    data = response.json()

    # Did the API return our fake ML data?
    assert data["analysis"]["summary"] == "This is a hardcoded fake transcription for testing."

    # VITAL: Did the API actually attempt to use the Factory?
    mock_get_processor.assert_called_once()
