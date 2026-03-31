from fastapi import FastAPI
from api import upload, job
from database import engine, Base
import models # Make sure models are loaded before create_all

# Create database tables if they don't exist
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Resume Upload API")

# Register the routes
app.include_router(upload.router)
app.include_router(job.router)

@app.get("/")
def root():
    return {"message": "API is running. POST to /upload-resume to upload files."}
