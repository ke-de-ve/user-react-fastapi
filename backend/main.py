from typing import List

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from fastapi.middleware.cors import CORSMiddleware
import duckdb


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


class Database:
    def __init__(self, db_path: str = "users.db"):
        self.connection = duckdb.connect(database=db_path, read_only=False)
        self._initialize_table()
    
    def _initialize_table(self):
        """Initialize the users table if it doesn't exist."""
        self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                first_name VARCHAR,
                last_name VARCHAR,
                department VARCHAR
            )
            """
        )
    
    def execute(self, query: str, parameters: tuple = ()):
        """Execute a SQL query with optional parameters."""
        return self.connection.execute(query, parameters)
    
    def fetch_one(self, query: str, parameters: tuple = ()):
        """Execute a query and fetch one result."""
        result = self.connection.execute(query, parameters)
        return result.fetchone()
    
    def fetch_all(self, query: str, parameters: tuple = ()):
        """Execute a query and fetch all results."""
        result = self.connection.execute(query, parameters)
        return result.fetchall()


# Create database instance
db = Database()


# helper functions using SQL

def _row_to_user(row) -> User:
    return User(id=row[0], first_name=row[1], last_name=row[2], department=row[3])


@app.get("/")
def root():
    return {"message": "FastAPI User API is running"}


@app.post("/users", response_model=User)
def create_user(user: User):
    # ensure unique id
    existing = db.fetch_one("SELECT id FROM users WHERE id = ?", (user.id,))
    if existing:
        raise HTTPException(status_code=400, detail="User with this ID already exists")

    db.execute(
        "INSERT INTO users (id, first_name, last_name, department) VALUES (?, ?, ?, ?)",
        (user.id, user.first_name, user.last_name, user.department),
    )
    return user


@app.get("/users", response_model=List[User])
def list_users():
    rows = db.fetch_all("SELECT id, first_name, last_name, department FROM users")
    return [_row_to_user(r) for r in rows]


@app.get("/users/{user_id}", response_model=User)
def get_user(user_id: int):
    row = db.fetch_one(
        "SELECT id, first_name, last_name, department FROM users WHERE id = ?",
        (user_id,),
    )
    if not row:
        raise HTTPException(status_code=404, detail="User not found")
    return _row_to_user(row)


@app.put("/users", response_model=User)
def update_user(user_update: UserUpdate):
    # check existence
    row = db.fetch_one("SELECT id FROM users WHERE id = ?", (user_update.id,))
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
    row = db.fetch_one("SELECT id FROM users WHERE id = ?", (user_id,))
    if not row:
        raise HTTPException(status_code=404, detail="User not found")
    
    db.execute("DELETE FROM users WHERE id = ?", (user_id,))
    return {"message": "User deleted successfully"}
