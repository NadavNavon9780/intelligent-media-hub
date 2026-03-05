# Intelligent Media Hub
![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)
![PostgreSQL](https://img.shields.io/badge/DB-PostgreSQL-blue.svg)

An asynchronous, multi-modal Machine Learning API and React frontend designed to process, analyze, and store various media types (Images, Audio, Text) using Hugging Face transformer models.

![Intelligent Media Hub Dashboard](frontend/src/assets/analyzing_state.png)
![Intelligent Media Hub Dashboard](frontend/src/assets/dashboard.png)

## System Architecture

This project implements a decoupled, microservice-style architecture containerized via Docker.

* **Frontend:** A React SPA (Single Page Application) built with Vite, utilizing an auto-polling state machine to seamlessly handle asynchronous backend processing without freezing the UI.
* **Backend:** A RESTful API built with FastAPI. It leverages Python's `BackgroundTasks` to offload heavy CPU-bound Machine Learning computations, ensuring the main Event Loop remains strictly non-blocking.
* **Database:** A PostgreSQL relational database managed via SQLAlchemy ORM, handling highly concurrent reads/writes and maintaining the state of asynchronous jobs.
* **Infrastructure:** Multi-container orchestration using `docker-compose`, completely isolating the OS-level dependencies (like FFmpeg) and ensuring cross-platform consistency.

## Core Features

* **Multi-Modal AI Processing:**
    * **Audio (`.wav`, `.mp3`):** Automatic Speech Recognition (ASR) using OpenAI's `whisper-tiny`.
    * **Text (`.txt`):** Abstractive document summarization using `distilbart-cnn-12-6`.
    * **Images (`.jpg`, `.jpeg`, `.png`):** Computer Vision labeling and feature extraction.
* **Asynchronous Job Queue:** Media uploads are instantly saved to the database with a `processing` state. A background worker thread handles the tensor math, preventing network timeouts.
* **Resilient Pagination:** The `/history` endpoint returns a wrapped JSON envelope with metadata, allowing the React frontend to navigate large datasets using mathematical offsets rather than loading everything into RAM.

## Technical Stack
* **Backend:** Python, FastAPI, SQLAlchemy, PyTorch, Hugging Face `transformers`, FFmpeg
* **Frontend:** React.js, Vite, Axios, CSS
* **DevOps & Data:** Docker, Docker Compose, PostgreSQL

## Design Patterns Implemented

1.  **The Factory Method (OOP):** The backend dynamically instantiates the correct `MediaProcessor` subclass (Audio, Text, or Image) at runtime based on the uploaded file extension, strictly adhering to the Open/Closed Principle.
2.  **Singleton Pattern:** ML models are loaded into memory once to avoid loading large files from disk on every request.
3.  **Dependency Injection:** Database sessions are injected directly into the API routes, ensuring database connections are opened and safely closed per request, preventing memory leaks.

## Technical Challenges & Solutions

**1. Event Loop & CPU Bottlenecks**
* **Challenge:** Machine learning models require heavy CPU processing. Running them directly in the API route blocked FastAPI's single-threaded event loop, freezing the server and preventing other users from making requests.
* **Solution:** Decoupled the ML processing from the API response. Used FastAPI `BackgroundTasks` to immediately return a success status to the user, while the heavy processing runs on a separate background thread. The database tracks the status (`processing` vs `completed` or `failed`).


**2. Model Cold Starts & Memory Usage**
* **Challenge:** Hugging Face models are large files. Loading them from the hard drive into memory for every single API request caused severe delays and high memory consumption.
* **Solution:** Implemented the Singleton pattern. Models are loaded into memory only once during the first request. Subsequent requests reuse the loaded model, dropping execution time from several seconds to milliseconds.

## Local Setup & Installation

Because the entire application is containerized, you do not need to install Python, Node, or PostgreSQL on your local machine.

**Prerequisites:**
* Docker Desktop installed and running.

**1. Clone the repository**
```bash
git clone [https://github.com/your-username/intelligent-media-hub.git](https://github.com/your-username/intelligent-media-hub.git)
cd intelligent-media-hub
```
**2. Build and run the containers**
```bash
docker-compose up --build
```
**3. Access the Application**
* Frontend UI: http://localhost:5173
* Backend API Documentation (Swagger): http://localhost:8000/docs

## Project Structure

```text
intelligent-media-hub/
│
├── app/                        # FastAPI Backend
│   ├── main.py                 # Application entry point & API routes
│   ├── models/                 # SQLAlchemy ORM models (database.py)
│   ├── services/               # Business logic & ML Integration
│   │   ├── factory.py          # ProcessorFactory implementation
│   │   └── processors/         # Base, Audio, Image, and Text processors
│   └── tests/                  # Pytest unit and integration tests
│
├── frontend/                   # React Frontend (Vite)
│   ├── src/
│   │   ├── components/         # MediaHistory, MediaUpload UI components
│   │   ├── App.jsx             # Main React application shell
│   │   └── App.css             # Global styling
│   ├── package.json            # Node dependencies
│   └── Dockerfile              # Node.js Alpine container blueprint
│
├── data/                       # Local volume mount for media storage
├── docker-compose.yml          # Multi-container orchestration (DB, API, UI)
├── Dockerfile                  # Python backend container blueprint
└── requirements.txt            # Python dependencies (Transformers, Torch, etc.)