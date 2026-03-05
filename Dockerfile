# 1. Use an official, lightweight Python 3.12 image
FROM python:3.12-slim

# 2. Set the working directory inside the container
WORKDIR /app

# 3. Install OS-level dependencies (FFmpeg for Whisper Audio)
RUN apt-get update && apt-get install -y ffmpeg && rm -rf /var/lib/apt/lists/*

# 4. Copy the requirements file and install Python libraries
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the rest of the backend code
# (We will exclude the frontend and venv using a .dockerignore file later)
COPY . .

# 6. Expose the port FastAPI runs on
EXPOSE 8000

# 7. Start the Uvicorn server
# We use 0.0.0.0 so it is accessible outside the container
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]