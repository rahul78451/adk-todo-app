import sqlite3
import os
from typing import List, Optional
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from pydantic import BaseModel

DB_FILE = "todos.db"

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                completed INTEGER NOT NULL DEFAULT 0
            )
        """)

def reset_db():
    with get_db() as conn:
        conn.execute("DROP TABLE IF EXISTS todos")
        conn.execute("""
            CREATE TABLE todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL DEFAULT '',
                completed INTEGER NOT NULL DEFAULT 0
            )
        """)

init_db()

app = FastAPI(title="Todo App")

class TodoCreate(BaseModel):
    title: str
    description: str = ""
    completed: bool = False

class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None

class Todo(BaseModel):
    id: int
    title: str
    description: str
    completed: bool

@app.get("/", response_class=FileResponse)
def read_root():
    return FileResponse(os.path.join("static", "index.html"))

@app.post("/todos/", response_model=Todo, status_code=status.HTTP_201_CREATED)
def create_todo(todo: TodoCreate):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO todos (title, description, completed) VALUES (?, ?, ?)",
            (todo.title, todo.description, 1 if todo.completed else 0)
        )
        conn.commit()
        todo_id = cursor.lastrowid
        cursor.execute("SELECT id, title, description, completed FROM todos WHERE id = ?", (todo_id,))
        row = cursor.fetchone()
        return {
            "id": row["id"],
            "title": row["title"],
            "description": row["description"],
            "completed": bool(row["completed"])
        }

@app.get("/todos/", response_model=List[Todo])
def list_todos():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, description, completed FROM todos ORDER BY id ASC")
        rows = cursor.fetchall()
        return [
            {
                "id": row["id"],
                "title": row["title"],
                "description": row["description"],
                "completed": bool(row["completed"])
            }
            for row in rows
        ]

@app.get("/todos/{todo_id}", response_model=Todo)
def get_todo(todo_id: int):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, description, completed FROM todos WHERE id = ?", (todo_id,))
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Todo not found")
        return {
            "id": row["id"],
            "title": row["title"],
            "description": row["description"],
            "completed": bool(row["completed"])
        }

@app.put("/todos/{todo_id}", response_model=Todo)
def update_todo(todo_id: int, todo_update: TodoUpdate):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, description, completed FROM todos WHERE id = ?", (todo_id,))
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Todo not found")

        current_title = row["title"]
        current_description = row["description"]
        current_completed = row["completed"]

        new_title = todo_update.title if todo_update.title is not None else current_title
        new_description = todo_update.description if todo_update.description is not None else current_description
        new_completed = 1 if (todo_update.completed if todo_update.completed is not None else bool(current_completed)) else 0

        cursor.execute(
            "UPDATE todos SET title = ?, description = ?, completed = ? WHERE id = ?",
            (new_title, new_description, new_completed, todo_id)
        )
        conn.commit()
        return {
            "id": todo_id,
            "title": new_title,
            "description": new_description,
            "completed": bool(new_completed)
        }

@app.patch("/todos/{todo_id}/toggle", response_model=Todo)
@app.post("/todos/{todo_id}/toggle", response_model=Todo)
def toggle_todo(todo_id: int):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, description, completed FROM todos WHERE id = ?", (todo_id,))
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Todo not found")

        new_completed = 0 if row["completed"] else 1
        cursor.execute(
            "UPDATE todos SET completed = ? WHERE id = ?",
            (new_completed, todo_id)
        )
        conn.commit()
        return {
            "id": row["id"],
            "title": row["title"],
            "description": row["description"],
            "completed": bool(new_completed)
        }

@app.delete("/todos/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(todo_id: int):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Todo not found")
        conn.commit()
        return None
