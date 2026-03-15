# Resume Upload API

A FastAPI-based backend service that allows users to upload resumes, stores them on disk securely, and maintains metadata in a PostgreSQL database using SQLAlchemy.

## 1. Directory Structure

```text
backend
├── api
│   └── upload.py        # Handles the /upload-resume endpoint
├── models
│   └── documents.py     # SQLAlchemy model for the documents table
├── database.py          # Database connection setup
├── main.py              # Application entry point
├── requirements.txt     # Python dependencies
└── README.md            # Setup and execution instructions
```

## 2. Setup Instructions

1. **Clone or Navigate to the project directory**
   ```bash
   cd resume_upload_api/backend
   ```

2. **Create a Virtual Environment & Install Dependencies**
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   
   pip install -r requirements.txt
   ```

## 3. Database Setup (PostgreSQL)

You will need a running PostgreSQL database. You can use an existing local installation or Docker:

```bash
# Using Docker (optional)
docker run --name pg-db -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=resumes_db -p 5432:5432 -d postgres
```

Update the `SQLALCHEMY_DATABASE_URL` in `database.py` with your credentials if they differ from the default:
`postgresql://postgres:postgres@localhost:5432/resumes_db`

The necessary tables (`documents`) will be automatically created when the FastAPI server starts.

## 4. Run the FastAPI Server

Start the application with Uvicorn:

```bash
uvicorn main:app --reload
```

The server will be available at: `http://127.0.0.1:8000`
Swagger UI Documentation will be available at: `http://127.0.0.1:8000/docs`

## 5. Testing the API

### Example API Request (Using cURL)

```bash
curl -X 'POST' \
  'http://127.0.0.1:8000/upload-resume' \
  -H 'accept: application/json' \
  -H 'Content-Type: multipart/form-data' \
  -F 'user_id=123-uuid-456' \
  -F 'file=@sample_resume.pdf'
```

### Testing with Postman
1. **Method**: `POST`
2. **URL**: `http://127.0.0.1:8000/upload-resume`
3. **Body**: Select `form-data`
4. **Fields**:
   - Key: `user_id` (Type: Text) | Value: `test-user-123`
   - Key: `file` (Type: File) | Value: Select any `.pdf` or `.docx` file from your computer.
5. **Send Request**, and you should receive a 200 OK response.

### Example Successful Response

```json
{
  "message": "uploaded",
  "file_id": "9c8c7a6a-0d5a-4f9b-81a0-61b47d9d2f1e",
  "file_path": "/storage/resumes/9c8c7a6a-0d5a-4f9b-81a0-61b47d9d2f1e.pdf"
}
```

The uploaded file will be physically saved in the `storage/resumes/` directory (created automatically relative to where you run the server).
