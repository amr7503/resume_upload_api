import uuid
import os
from fastapi import APIRouter, File, UploadFile, Form, HTTPException, Depends
from sqlalchemy.orm import Session
from models.documents import Document
from database import get_db

router = APIRouter()

# Defining storage directory. Using relative path for cross-platform compatibility
import platform
if platform.system() == "Windows":
    STORAGE_DIR = os.path.join(os.getcwd(), "storage", "resumes")
else:
    STORAGE_DIR = "/storage/resumes/"

os.makedirs(STORAGE_DIR, exist_ok=True)

@router.post("/upload-resume")
async def upload_resume(
    user_id: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    if not file:
        raise HTTPException(status_code=400, detail="File missing")
    
    # Extract file extension
    filename = file.filename or ""
    file_extension = ""
    if "." in filename:
        file_extension = filename.split(".")[-1].lower()

    if file_extension not in ["pdf", "docx"]:
        raise HTTPException(status_code=400, detail="Invalid file type")
        
    try:
        # Generate unique UUID for the file
        file_uuid = uuid.uuid4()
        
        # Save file to disk
        new_filename = f"{file_uuid}.{file_extension}"
        file_path = os.path.join(STORAGE_DIR, new_filename)
        
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
            
        # Save metadata to database
        new_doc = Document(
            id=file_uuid,
            user_id=user_id,
            file_type=file_extension,
            file_path=file_path
        )
        db.add(new_doc)
        db.commit()
        db.refresh(new_doc)
        
        return {
            "message": "uploaded",
            "file_id": str(file_uuid),
            "file_path": file_path
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
