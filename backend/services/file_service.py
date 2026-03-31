import os
import uuid

# Storage directory - always use /storage/resumes/ style path for the response
STORAGE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "storage", "resumes")
os.makedirs(STORAGE_DIR, exist_ok=True)

def save_file_to_disk(file_uuid: uuid.UUID, file_extension: str, content: bytes) -> tuple[str, str]:
    """
    Saves the file to disk.
    Returns a tuple of (absolute_file_path, response_file_path).
    """
    new_filename = f"{file_uuid}.{file_extension}"
    absolute_file_path = os.path.join(STORAGE_DIR, new_filename)
    response_file_path = f"/storage/resumes/{new_filename}"
    
    with open(absolute_file_path, "wb") as f:
        f.write(content)
        
    return absolute_file_path, response_file_path

def delete_file(absolute_file_path: str):
    """
    Deletes the file from disk if it exists.
    """
    if os.path.exists(absolute_file_path):
        os.remove(absolute_file_path)
