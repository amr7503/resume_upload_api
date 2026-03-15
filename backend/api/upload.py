import uuid
import os
import shutil
from fastapi import APIRouter, File, UploadFile, Form, HTTPException, Depends
from sqlalchemy.orm import Session
from models.documents import Document
from database import get_db

router = APIRouter()

# Storage directory - always use /storage/resumes/ style path for the response
STORAGE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "storage", "resumes")
os.makedirs(STORAGE_DIR, exist_ok=True)

# Max file size: 10 MB
MAX_FILE_SIZE = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {"pdf", "docx"}


@router.post("/upload-resume")
async def upload_resume(
    user_id: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Step 1 – Validate file presence
    if not file or not file.filename:
        raise HTTPException(status_code=400, detail="File missing")

    # Extract and validate file extension
    filename = file.filename
    file_extension = ""
    if "." in filename:
        file_extension = filename.rsplit(".", 1)[-1].lower()

    if file_extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type '{file_extension}'. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    # Check file size (read content once)
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum allowed size is {MAX_FILE_SIZE // (1024 * 1024)} MB"
        )

    # Step 2 – Generate unique file ID
    file_uuid = uuid.uuid4()

    # Step 3 – Save file to disk
    new_filename = f"{file_uuid}.{file_extension}"
    absolute_file_path = os.path.join(STORAGE_DIR, new_filename)
    # Build the canonical response path
    response_file_path = f"/storage/resumes/{new_filename}"

    try:
        with open(absolute_file_path, "wb") as f:
            f.write(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File save failure: {str(e)}")

    # Step 4 – Save metadata to PostgreSQL
    try:
        new_doc = Document(
            id=file_uuid,
            user_id=user_id,
            file_type=file_extension,
            file_path=response_file_path
        )
        db.add(new_doc)
        db.commit()
        db.refresh(new_doc)
    except Exception as e:
        db.rollback()
        # Clean up the saved file if DB insert fails
        if os.path.exists(absolute_file_path):
            os.remove(absolute_file_path)
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

    # Step 5 – Return response
    return {
        "message": "uploaded",
        "file_id": str(file_uuid),
        "file_path": response_file_path
    }
