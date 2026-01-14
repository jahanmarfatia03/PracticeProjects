from sqlalchemy import Column, String, Boolean
import uuid
from database import Base

class TodoModel(Base):
    __tablename__ = "todos"

    id = Column(String, primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    title = Column(String, index=True, nullable=False)
    completed = Column(Boolean, default=False)
