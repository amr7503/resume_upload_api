from sqlalchemy.orm import Session
from models.jobs import Job
from workers.tasks import process_resume_task
import uuid

def create_background_job(db: Session, file_id: uuid.UUID, file_path: str) -> Job:
    # Create the job in db with status "pending"
    new_job = Job(file_id=file_id, status="pending")
    db.add(new_job)
    db.commit()
    db.refresh(new_job)

    # Queue the celery task
    process_resume_task.delay(str(new_job.id), str(file_id), file_path)

    return new_job
