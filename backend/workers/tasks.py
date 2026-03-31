from workers.celery_worker import celery_app
from database import SessionLocal
from models.jobs import Job
from models.parsed_data import ParsedData
from sqlalchemy.orm import Session
import time
from datetime import datetime, timezone

def process_resume_mock(file_path):
    # Mock behavior simulating parsing via AI pipelines
    time.sleep(5)  # simulate processing delay
    return {
        "skills": ["Python", "FastAPI", "Machine Learning", "Redis"],
        "experience": "2 years"
    }

@celery_app.task(name="workers.tasks.process_resume_task", bind=True)
def process_resume_task(self, job_id_str: str, file_id_str: str, file_path: str):
    db: Session = SessionLocal()
    try:
        # Update job status to processing
        job = db.query(Job).filter(Job.id == job_id_str).first()
        if job:
            job.status = "processing"
            job.updated_at = datetime.now(timezone.utc)
            db.commit()

        # Mock extracting data from resume
        parsed_result = process_resume_mock(file_path)

        # Save parsed data to DB
        parsed_data = ParsedData(
            file_id=file_id_str,
            parsed_json=parsed_result
        )
        db.add(parsed_data)
        
        # Mark job as completed
        if job:
            job.status = "completed"
            job.updated_at = datetime.now(timezone.utc)
        
        db.commit()

        return parsed_result
    except Exception as e:
        db.rollback()
        # Mark job as failed
        job = db.query(Job).filter(Job.id == job_id_str).first()
        if job:
            job.status = "failed"
            job.updated_at = datetime.now(timezone.utc)
            db.commit()
        raise e
    finally:
        db.close()
