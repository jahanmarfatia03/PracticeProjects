from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os
import mimetypes

# Fix MIME types for Windows
mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("text/css", ".css")

from sqlalchemy.orm import Session
from typing import List
from uuid import UUID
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

@app.patch("/todos/{id}", response_model=schemas.Todo, summary="Update a todo", operation_id="updateTodo")
def updateTodo(id: UUID, todo: schemas.TodoUpdate, db: Session = Depends(get_db)):
    """
    Update a todo
    """
    updated_todo = crud.update_todo(db=db, todo_id=id, todo=todo)
    if not updated_todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return updated_todo

@app.delete("/todos/{id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a todo by ID", operation_id="deleteTodo")
def deleteTodo(id: UUID, db: Session = Depends(get_db)):
    """
    Delete a todo by ID
    """
    success = crud.delete_todo(db=db, todo_id=id)
    if not success:
        raise HTTPException(status_code=404, detail="Todo not found")
    if not success:
        raise HTTPException(status_code=404, detail="Todo not found")
    return None

# Mount static files
# Ensure the directory exists before mounting to avoid errors during development if build not run yet
if os.path.exists("static"):
    app.mount("/assets", StaticFiles(directory="static/assets"), name="assets")

@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    # Determine the file path
    file_path = f"static/{full_path}"
    
    # If it's a file and exists, serve it
    if os.path.exists(file_path) and os.path.isfile(file_path):
        return FileResponse(file_path)
        
    # Otherwise, return index.html (SPA Fallback)
    index_path = "static/index.html"
    if os.path.exists(index_path):
        return FileResponse(index_path)
        
    return {"message": "Frontend not built. Please run 'npm run build' in frontend directory."}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=3000)
