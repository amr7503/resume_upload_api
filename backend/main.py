from fastapi import FastAPI
from api import upload
from database import engine, Base

# Create database tables if they don't exist
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Resume Upload API")

# Register the routes
app.include_router(upload.router)

@app.get("/")
def root():
    return {"message": "API is running. POST to /upload-resume to upload files."}
