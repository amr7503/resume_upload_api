# 📄 Resume Upload API

A production-ready **FastAPI** backend service for uploading, storing, and asynchronously processing resume documents. The API accepts resume files (PDF, DOCX), saves them to disk with unique identifiers, and queues them for background processing using **Celery** and **Redis**. Information and parsing results are stored in a **PostgreSQL** database.

> This service is designed to integrate with downstream systems such as NLP resume parsing pipelines and candidate management platforms.

---

## 📌 Tech Stack

| Component          | Technology       |
|--------------------|------------------|
| Backend Framework  | FastAPI          |
| Database           | PostgreSQL       |
| ORM                | SQLAlchemy       |
| Task Queue         | Celery           |
| Message Broker     | Redis            |
| Containerization   | Docker (Optional)|

---

## 📁 Folder Structure

```
resume_upload_api/
│
├── .gitignore
│
└── backend/
    ├── api/
    │   ├── __init__.py
    │   ├── job.py               # Job status and Extracted data endpoints
    │   └── upload.py            # POST /upload-resume endpoint handler
    │
    ├── models/
    │   ├── __init__.py
    │   ├── documents.py         # SQLAlchemy model for the 'documents' table
    │   ├── jobs.py              # SQLAlchemy model for the 'jobs' tracking table
    │   └── parsed_data.py       # SQLAlchemy model for the 'parsed_data' (JSONB)
    │
    ├── services/
    │   ├── __init__.py
    │   ├── file_service.py      # Handles saving and deleting files from disk
    │   └── job_service.py       # Handles enqueuing Celery jobs
    │
    ├── workers/
    │   ├── __init__.py
    │   ├── celery_worker.py     # Celery app initialization
    │   └── tasks.py             # Celery background tasks (AI Pipeline mock)
    │
    ├── database.py              # Database engine, session & dependency setup
    ├── main.py                  # FastAPI app initialization & route registration
    ├── requirements.txt         # Python dependencies
    ├── test_upload.py           # Automated test script (4 test cases)
    ├── sample_resume.pdf        # Sample file for testing
    └── README.md                # This file
```

**Runtime directories (auto-created):**
```
backend/
└── storage/
    └── resumes/                 # Uploaded files stored here as {uuid}.pdf
```

---

## ⚙️ Installation & Setup

### Prerequisites

- **Python 3.8+** installed
- **PostgreSQL** installed and running locally
- **Redis** installed and running locally

### Step 1 — Clone the repository

```bash
git clone <your-repo-url>
cd resume_upload_api/backend
```

### Step 2 — Create and Activate a virtual environment

```bash
python -m venv venv

# Windows (PowerShell):
venv\Scripts\activate

# macOS / Linux:
source venv/bin/activate
```

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🗄️ Database Setup

### 1. Create the database

Open **pgAdmin 4** or the `psql` CLI and run:

```sql
CREATE DATABASE resumes_db;
```

### 2. Configure connection (if needed)

The default connection string in `database.py` is:
```python
SQLALCHEMY_DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/resumes_db"
```
_(Update with your username/password if necessary)_

### 3. Table auto-creation

All tables (`documents`, `jobs`, `parsed_data`) are **created automatically** when the server starts via SQLAlchemy metadata.

---

## 🚀 Running the Pipeline (Final Working Way)

To run the full async architecture, you need **three** running services in separate terminals:

### 1. Start Redis
Make sure your Redis server is running on port 6379 natively, via docker, or via WSL:
```bash
redis-server
```

### 2. Start the FastAPI Server
From the `backend/` directory with venv activated:
```bash
uvicorn main:app --reload
```

### 3. Start the Celery Worker
In a new terminal from the `backend/` directory with venv activated:
> **Windows Note:** Use `-P solo` to prevent multiprocessing issues.
```bash
celery -A workers.celery_worker worker -Q resume_processing --loglevel=info -P solo
```

---

## 📨 API Specification

### 1. Upload Resume
`POST /upload-resume`

Uploads the file, creates a record in `documents`, and immediately pushes a job to the Celery `resume_processing` queue. Returns a `job_id` instead of locking the request while processing.

**Form Data:**
- `file`: The `.pdf` or `.docx` file.
- `user_id`: String ID of the user.

**Response (200 OK):**
```json
{
  "message": "uploaded",
  "file_id": "9c8c7a6a-0d5a...",
  "job_id": "123e4567-e89b...",
  "status": "processing"
}
```

### 2. Get Job Status
`GET /job-status/{job_id}`

Checks if the background job has finished processing. Statuses cycle from `pending` -> `processing` -> `completed` (or `failed`).

**Response (200 OK):**
```json
{
  "job_id": "123e4567-e89b...",
  "status": "completed"
}
```

### 3. Get Parsed Resume Data
`GET /resume-data/{file_id}`

Fetches the parsed NLP output JSON for a requested resume. Can only be accessed after a job has successfully completed.

**Response (200 OK):**
```json
{
  "file_id": "9c8c7a6a-0d5a...",
  "parsed_json": {
    "skills": ["Python", "FastAPI", "Machine Learning", "Redis"],
    "experience": "2 years"
  }
}
```

---

## 🗃️ Database Schema

1. **`documents` Table:**
Stores physical file mapping, UUID, `user_id`, file path, and timestamps.

2. **`jobs` Table:**
Stores async tracking data, `job_id` (UUID), `file_id` (Foreign Key to documents), `status` (string), and timestamps.

3. **`parsed_data` Table:**
Stores the NLP extracted metadata holding `file_id` (Foreign Key) and `parsed_json` (PostgreSQL JSONB Type).

---

## 🔄 Async Processing Flow (Past vs Final Work)

### Past Synchronous Approach:
```
upload → save → response
(Blocking request if parsing takes time)
```

### New Asynchronous Architecture (Current Approach):
```
Client Request ─▶ POST /upload-resume
                        │
                        ▼
                Step 1: Save file to disk
                        │
                        ▼
                Step 2: Insert into 'documents' DB
                        │
                        ▼
                Step 3: Create Job tracking record ('jobs' DB)
                        │
                        ▼
                Step 4: .delay() Celery Task (push to Redis)
                        │
                        ▼
                Step 5: Return 200 OK (Job ID & processing status)
                        │                 
       (Asynchronous worker takes over)
                        │                 
      Celery Worker reads task from Redis
                        │
                        ▼
      Run Mock AI Pipeline (5s simulated delay)
                        │
                        ▼
      Insert JSON extracted results into 'parsed_data' DB
                        │
                        ▼
      Update 'jobs' status to 'completed'
```

---

## 📝 License

This project was built as part of an internship assignment at **EpiScholar**.
