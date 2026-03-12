from typing import List

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(title="User API")

# allow CORS for http://localhost:5173, which is perfect for a Vite React app.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class User(BaseModel):
    id: int = Field(..., description="User ID provided by client")
    first_name: str
    last_name: str
    department: str


# used for update operations; the ID is included in the payload rather than the URL
class UserUpdate(BaseModel):
    id: int = Field(..., description="User ID to update")
    first_name: str
    last_name: str
    department: str


# DuckDB connection. Use a file-based database for persistence.
import duckdb

db = duckdb.connect(database="users.db", read_only=False)

# initialize table
# columns mirror User model
_db_setup = db.execute(
    """
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        first_name VARCHAR,
        last_name VARCHAR,
        department VARCHAR
    )
    """
).fetchall()


# helper functions using SQL

def _row_to_user(row) -> User:
    return User(id=row[0], first_name=row[1], last_name=row[2], department=row[3])


@app.get("/")
def root():
    return {"message": "FastAPI User API is running"}


@app.post("/users", response_model=User)
def create_user(user: User):
    # ensure unique id
    existing = db.execute("SELECT id FROM users WHERE id = ?", (user.id,)).fetchone()
    if existing:
        raise HTTPException(status_code=400, detail="User with this ID already exists")

    db.execute(
        "INSERT INTO users (id, first_name, last_name, department) VALUES (?, ?, ?, ?)",
        (user.id, user.first_name, user.last_name, user.department),
    )
    return user


@app.get("/users", response_model=List[User])
def list_users():
    rows = db.execute("SELECT id, first_name, last_name, department FROM users").fetchall()
    return [_row_to_user(r) for r in rows]


@app.get("/users/{user_id}", response_model=User)
def get_user(user_id: int):
    row = db.execute(
        "SELECT id, first_name, last_name, department FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="User not found")
    return _row_to_user(row)


@app.put("/users", response_model=User)
def update_user(user_update: UserUpdate):
    # check existence
    row = db.execute("SELECT id FROM users WHERE id = ?", (user_update.id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="User not found")

    db.execute(
        "UPDATE users SET first_name = ?, last_name = ?, department = ? WHERE id = ?",
        (user_update.first_name, user_update.last_name, user_update.department, user_update.id),
    )
    return User(
        id=user_update.id,
        first_name=user_update.first_name,
        last_name=user_update.last_name,
        department=user_update.department,
    )


@app.delete("/users/{user_id}")
def delete_user(user_id: int):
    # check existence
    row = db.execute("SELECT id FROM users WHERE id = ?", (user_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="User not found")
    
    db.execute("DELETE FROM users WHERE id = ?", (user_id,))
    return {"message": "User deleted successfully"}
