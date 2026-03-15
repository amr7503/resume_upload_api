# 📄 Resume Upload API

A production-ready **FastAPI** backend service for uploading and storing resume documents. The API accepts resume files (PDF, DOCX), saves them to disk with unique identifiers, and stores file metadata in a **PostgreSQL** database via **SQLAlchemy** ORM.

> This service is designed to integrate with downstream systems such as resume parsing pipelines and candidate management platforms.

---

## 📌 Tech Stack

| Component          | Technology       |
|--------------------|------------------|
| Backend Framework  | FastAPI          |
| Database           | PostgreSQL       |
| ORM                | SQLAlchemy       |
| Caching (Future)   | Redis            |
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
    │   └── upload.py            # POST /upload-resume endpoint handler
    │
    ├── models/
    │   ├── __init__.py
    │   └── documents.py         # SQLAlchemy model for the 'documents' table
    │
    ├── database.py              # Database engine, session & dependency setup
    ├── main.py                  # FastAPI app initialization & route registration
    ├── requirements.txt         # Python dependencies
    ├── test_upload.py           # Automated test script (4 test cases)
    ├── sample_resume.pdf        # Sample file for quick testing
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
- **PostgreSQL** installed and running locally ([Download here](https://www.postgresql.org/download/))

### Step 1 — Clone the repository

```bash
git clone <your-repo-url>
cd resume_upload_api/backend
```

### Step 2 — Create a virtual environment

```bash
python -m venv venv
```

### Step 3 — Activate the virtual environment

```bash
# Windows (PowerShell):
venv\Scripts\activate

# macOS / Linux:
source venv/bin/activate
```

> ⚠️ **Windows users:** If you get an execution policy error, run this first:
> ```bash
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

### Step 4 — Install dependencies

```bash
pip install -r requirements.txt
```

**Dependencies installed:**
| Package            | Purpose                              |
|--------------------|--------------------------------------|
| `fastapi`          | Web framework                        |
| `uvicorn[standard]`| ASGI server to run FastAPI           |
| `sqlalchemy`       | ORM for database operations          |
| `psycopg2-binary`  | PostgreSQL driver for Python         |
| `python-multipart` | Required for file upload handling    |

---

## 🗄️ Database Setup

### 1. Create the database

Open **pgAdmin 4** or the `psql` CLI and run:

```sql
CREATE DATABASE resumes_db;
```

### 2. Configure connection (if needed)

The default connection string in `database.py` is:

```
postgresql://postgres:postgres@localhost:5432/resumes_db
```

If your PostgreSQL username, password, or port is different, update line 5 in `database.py`:

```python
SQLALCHEMY_DATABASE_URL = "postgresql://<username>:<password>@localhost:<port>/resumes_db"
```

### 3. Table auto-creation

The `documents` table is **created automatically** when the server starts — no manual migration needed.

---

## 🚀 Running the Server

From the `backend/` directory (with venv activated):

```bash
uvicorn main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

| URL                              | Description                    |
|----------------------------------|--------------------------------|
| http://127.0.0.1:8000            | Root endpoint (health check)   |
| http://127.0.0.1:8000/docs       | Swagger UI (interactive docs)  |
| http://127.0.0.1:8000/redoc      | ReDoc (alternative docs)       |

---

## 📨 API Specification

### `POST /upload-resume`

Upload a resume file with user identification.

**Content-Type:** `multipart/form-data`

#### Request Parameters

| Field     | Type   | Required | Description                        |
|-----------|--------|----------|------------------------------------|
| `file`    | File   | Yes      | Resume file (`.pdf` or `.docx`)    |
| `user_id` | String | Yes      | ID of the user uploading the resume|

#### Example Request (cURL)

```bash
curl -X POST http://127.0.0.1:8000/upload-resume \
  -F "user_id=123" \
  -F "file=@resume.pdf"
```

#### Success Response — `200 OK`

```json
{
  "message": "uploaded",
  "file_id": "9c8c7a6a-0d5a-4f9b-81a0-61b47d9d2f1e",
  "file_path": "/storage/resumes/9c8c7a6a-0d5a-4f9b-81a0-61b47d9d2f1e.pdf"
}
```

| Field       | Description                              |
|-------------|------------------------------------------|
| `message`   | Upload status confirmation               |
| `file_id`   | Unique UUID assigned to the uploaded file |
| `file_path` | Storage location of the saved file       |

#### Error Responses

| Scenario               | Status Code | Response Detail                                           |
|------------------------|-------------|-----------------------------------------------------------|
| File missing           | `400`       | `"File missing"`                                          |
| Invalid file type      | `400`       | `"Invalid file type 'txt'. Allowed types: pdf, docx"`     |
| File too large (>10MB) | `400`       | `"File too large. Maximum allowed size is 10 MB"`         |
| File save failure      | `500`       | `"File save failure: ..."`                                |
| Database error         | `500`       | `"Database error: ..."`                                   |

---

## 🗃️ Database Schema

### Table: `documents`

| Column        | Type      | Description                          |
|---------------|-----------|--------------------------------------|
| `id`          | UUID      | Primary key (auto-generated)         |
| `user_id`     | String    | ID of the user who uploaded the file |
| `file_type`   | String    | File extension (`pdf`, `docx`)       |
| `file_path`   | String    | Storage path of the uploaded file    |
| `uploaded_at` | Timestamp | UTC timestamp of the upload          |

#### Example Record

| id                                   | user_id | file_type | file_path                                              | uploaded_at         |
|--------------------------------------|---------|-----------|--------------------------------------------------------|---------------------|
| 9c8c7a6a-0d5a-4f9b-81a0-61b47d9d2f1e | 123     | pdf       | /storage/resumes/9c8c7a6a-0d5a-4f9b-81a0-61b47d9d2f1e.pdf | 2026-03-15 10:55:00 |

---

## 🔄 Processing Flow

```
Client Request ──▶ POST /upload-resume (multipart/form-data)
                        │
                        ▼
                Step 1: Validate file presence & type
                        │
                        ▼
                Step 2: Check file size (≤ 10 MB)
                        │
                        ▼
                Step 3: Generate unique UUID
                        │
                        ▼
                Step 4: Save file to /storage/resumes/{uuid}.{ext}
                        │
                        ▼
                Step 5: Insert metadata into PostgreSQL
                        │
                        ▼
                Step 6: Return JSON response
```

---

## 🧪 Testing

### Option 1 — Swagger UI (Recommended for quick testing)

1. Start the server: `uvicorn main:app --reload`
2. Open **http://127.0.0.1:8000/docs** in your browser
3. Click **POST /upload-resume** → **Try it out**
4. Enter a `user_id` (e.g., `123`) and choose a PDF/DOCX file
5. Click **Execute**

### Option 2 — Postman

1. **Method:** `POST`
2. **URL:** `http://127.0.0.1:8000/upload-resume`
3. **Body** → Select **form-data**
4. Add fields:
   | Key       | Type | Value                          |
   |-----------|------|--------------------------------|
   | `user_id` | Text | `123`                          |
   | `file`    | File | Select a `.pdf` or `.docx` file|
5. Click **Send** → Expect `200 OK`

### Option 3 — Automated Test Script

With the server running, open a second terminal:

```bash
cd resume_upload_api/backend
venv\Scripts\activate
pip install requests
python test_upload.py
```

**Test cases covered:**

| #  | Test Case                | Expected Result    |
|----|--------------------------|--------------------|
| 1  | Upload valid PDF         | `200` — Success    |
| 2  | Upload without file      | `422` — Validation |
| 3  | Upload unsupported format| `400` — Error      |
| 4  | Upload large file (>10MB)| `400` — Error      |

---

## 📝 License

This project was built as part of an internship assignment at **EpiScholar**.
