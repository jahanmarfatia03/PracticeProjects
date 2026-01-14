from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import models, schemas, crud
from database import engine, get_db

# Create the database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="To-Do App API",
    description="A simple API to manage a list of To-Do items.",
    version="1.0.0"
)

@app.get("/todos", response_model=List[schemas.Todo], summary="List all todos", operation_id="getTodos")
def getTodos(db: Session = Depends(get_db)):
    """
    List all todos
    """
    return crud.get_todos(db)

@app.post("/todos", response_model=schemas.Todo, status_code=status.HTTP_201_CREATED, summary="Create a new todo", operation_id="createTodo")
def createTodo(todo: schemas.TodoCreate, db: Session = Depends(get_db)):
    """
    Create a new todo
    """
    return crud.create_todo(db=db, todo=todo)

@app.delete("/todos/{id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a todo by ID", operation_id="deleteTodo")
def deleteTodo(id: str, db: Session = Depends(get_db)):
    """
    Delete a todo by ID
    """
    success = crud.delete_todo(db=db, todo_id=id)
    if not success:
        raise HTTPException(status_code=404, detail="Todo not found")
    return None

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3000)
