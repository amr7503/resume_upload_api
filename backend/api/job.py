from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models.jobs import Job
from models.parsed_data import ParsedData

router = APIRouter()

@router.get("/job-status/{job_id}")
def get_job_status(job_id: str, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return {
        "job_id": str(job.id),
        "status": job.status
    }

@router.get("/resume-data/{file_id}")
def get_resume_data(file_id: str, db: Session = Depends(get_db)):
    data = db.query(ParsedData).filter(ParsedData.file_id == file_id).first()
    if not data:
        raise HTTPException(status_code=404, detail="Parsed data not found")
    
    return {
        "file_id": str(data.file_id),
        "parsed_json": data.parsed_json
    }
