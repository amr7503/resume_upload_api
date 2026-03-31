import uuid
from sqlalchemy import Column, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from database import Base

class ParsedData(Base):
    __tablename__ = "parsed_data"

    id = Column(Integer, primary_key=True, autoincrement=True)
    file_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=False, unique=True)
    parsed_json = Column(JSONB, nullable=False)
