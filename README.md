# FastAPI Todo Application

A simple and lightweight Todo application built with FastAPI and SQLite, featuring a vanilla HTML/JS frontend and unit test coverage.

## Features

- **FastAPI Backend**: Clean REST API endpoints for CRUD operations and completion toggling.
- **SQLite Database**: Persistent database storage using standard library `sqlite3`.
- **Frontend UI**: Responsive HTML/CSS/JavaScript web interface served at `/`.
- **Automated Tests**: Comprehensive test suite using `pytest` and FastAPI `TestClient`.

## API Endpoints

- `GET /`: Serves the HTML frontend interface (`static/index.html`).
- `GET /todos/`: Retrieve all todo items.
- `POST /todos/`: Create a new todo item.
- `GET /todos/{todo_id}`: Retrieve a specific todo item by ID.
- `PUT /todos/{todo_id}`: Update title, description, or completion status of a todo item.
- `PATCH /todos/{todo_id}/toggle`: Toggle completion status of a todo item.
- `DELETE /todos/{todo_id}`: Delete a todo item.

## Getting Started

### Prerequisites

Python 3.10+ installed.

### Installation

1. Clone or download the repository.
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running the Application

Start the server using `uvicorn`:
```bash
uvicorn app:app --reload
```
Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser.

### Running Tests

Run the test suite with `pytest`:
```bash
pytest -v
```
