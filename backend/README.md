# Resume Upload API

A **FastAPI**-based backend service that allows users to upload resumes, stores them on disk, and maintains metadata in a **PostgreSQL** database using **SQLAlchemy**.

---

## 📁 Directory Structure

```
backend
├── api
│   └── upload.py          # Handles the /upload-resume endpoint
├── models
│   └── documents.py       # SQLAlchemy model for the documents table
├── database.py            # Database engine & session setup
├── main.py                # Application entry point
├── requirements.txt       # Python dependencies
├── test_upload.py         # Automated test script
└── README.md
```

---

## ⚙️ Setup Instructions

### 1. Navigate to the backend directory

```bash
cd resume_upload_api/backend
```

### 2. Create a virtual environment and install dependencies

```bash
python -m venv venv

# Activate on Windows:
venv\Scripts\activate

# Activate on macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

---

## 🗄️ Database Setup (PostgreSQL)

### Option A — Local PostgreSQL Installation

1. Download and install PostgreSQL from [https://www.postgresql.org/download/](https://www.postgresql.org/download/).
2. During installation, set the superuser password (default used in code: `postgres`).
3. Open **pgAdmin 4** or **psql** CLI and create the database:

```sql
CREATE DATABASE resumes_db;
```

### Option B — Docker (optional)

```bash
docker run --name pg-resumes -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=resumes_db -p 5432:5432 -d postgres
```

### Connection String

The default connection string in `database.py` is:

```
postgresql://postgres:postgres@localhost:5432/resumes_db
```

Update the `SQLALCHEMY_DATABASE_URL` variable in `database.py` if your credentials differ.

> The `documents` table is created **automatically** when the server starts.

---

## 🚀 Running the FastAPI Server

```bash
uvicorn main:app --reload
```

- **API Base URL:** `http://127.0.0.1:8000`
- **Swagger UI (interactive docs):** `http://127.0.0.1:8000/docs`
- **ReDoc:** `http://127.0.0.1:8000/redoc`

---

## 📨 API Specification

### `POST /upload-resume`

**Content-Type:** `multipart/form-data`

| Field     | Type   | Description                        |
|-----------|--------|------------------------------------|
| `file`    | File   | Resume file (PDF or DOCX)          |
| `user_id` | String | ID of the user uploading the resume |

### Example Request (cURL)

```bash
curl -X POST http://127.0.0.1:8000/upload-resume \
  -F "user_id=123" \
  -F "file=@resume.pdf"
```

### Example Successful Response

```json
{
  "message": "uploaded",
  "file_id": "9c8c7a6a-0d5a-4f9b-81a0-61b47d9d2f1e",
  "file_path": "/storage/resumes/9c8c7a6a-0d5a-4f9b-81a0-61b47d9d2f1e.pdf"
}
```

### Error Responses

| Scenario               | Status Code | Detail                              |
|------------------------|-------------|--------------------------------------|
| File missing           | 400         | `"File missing"`                    |
| Invalid file type      | 400         | `"Invalid file type 'txt'..."`       |
| File too large (>10MB) | 400         | `"File too large..."`               |
| Database error         | 500         | `"Database error: ..."`             |
| File save failure      | 500         | `"File save failure: ..."`          |

---

## 🧪 Testing with Postman

1. Open Postman and create a **new request**.
2. Set method to **POST**.
3. Set URL to `http://127.0.0.1:8000/upload-resume`.
4. Go to the **Body** tab → select **form-data**.
5. Add the following fields:

| Key       | Type | Value                      |
|-----------|------|----------------------------|
| `user_id` | Text | `test-user-123`            |
| `file`    | File | Select a `.pdf` or `.docx` |

6. Click **Send**.
7. You should receive a **200 OK** response with the upload confirmation JSON.

### Automated Test Script

You can also run the included Python test script (requires the server to be running):

```bash
pip install requests
python test_upload.py
```

This runs all 4 test cases:
- ✅ Upload valid PDF
- ✅ Upload without file (validation error)
- ✅ Upload unsupported format (error)
- ✅ Upload large file (handled gracefully)

---

## 🗃️ Database Schema

### Table: `documents`

| Column       | Type      | Description              |
|-------------|-----------|--------------------------|
| `id`        | UUID      | Primary key              |
| `user_id`   | String    | ID of the uploader       |
| `file_type` | String    | File format (pdf, docx)  |
| `file_path` | String    | Storage location         |
| `uploaded_at` | Timestamp | Time of upload          |
