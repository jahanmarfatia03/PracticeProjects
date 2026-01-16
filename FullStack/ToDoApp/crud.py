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

def update_todo(db: Session, todo_id: uuid.UUID, todo: schemas.TodoUpdate):
    db_todo = db.query(models.TodoModel).filter(models.TodoModel.id == str(todo_id)).first()
    if db_todo:
        update_data = todo.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_todo, key, value)
        db.commit()
        db.refresh(db_todo)
        return db_todo
    return None

def delete_todo(db: Session, todo_id: uuid.UUID):
    db_todo = db.query(models.TodoModel).filter(models.TodoModel.id == str(todo_id)).first()
    if db_todo:
        db.delete(db_todo)
        db.commit()
        return True
    return False
