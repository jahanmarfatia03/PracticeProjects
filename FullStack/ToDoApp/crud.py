from sqlalchemy.orm import Session
import models, schemas
import uuid

def get_todos(db: Session):
    return db.query(models.TodoModel).all()

def create_todo(db: Session, todo: schemas.TodoCreate):
    db_todo = models.TodoModel(
        id=str(uuid.uuid4()),
        title=todo.title,
        completed=todo.completed
    )
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo

def delete_todo(db: Session, todo_id: str):
    db_todo = db.query(models.TodoModel).filter(models.TodoModel.id == todo_id).first()
    if db_todo:
        db.delete(db_todo)
        db.commit()
        return True
    return False
