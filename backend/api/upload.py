import uuid
import os
import shutil
from fastapi import APIRouter, File, UploadFile, Form, HTTPException, Depends
from sqlalchemy.orm import Session
from models.documents import Document
from database import get_db
from services.file_service import save_file_to_disk, delete_file
from services.job_service import create_background_job

router = APIRouter()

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
    try:
        absolute_file_path, response_file_path = save_file_to_disk(file_uuid, file_extension, content)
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
        delete_file(absolute_file_path)
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")

    # Step 5 - Create background job
    job = create_background_job(db, file_uuid, absolute_file_path)

    # Step 6 - Return response
    return {
        "message": "uploaded",
        "file_id": str(file_uuid),
        "job_id": str(job.id),
        "status": "processing"
    }
