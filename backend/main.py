from typing import Dict, List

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


class UserUpdate(BaseModel):
    first_name: str
    last_name: str
    department: str


users: Dict[int, User] = {}


@app.get("/")
def root():
    return {"message": "FastAPI User API is running"}


@app.post("/users", response_model=User)
def create_user(user: User):
    if user.id in users:
        raise HTTPException(status_code=400, detail="User with this ID already exists")

    users[user.id] = user
    return user


@app.get("/users", response_model=List[User])
def list_users():
    return list(users.values())


@app.get("/users/{user_id}", response_model=User)
def get_user(user_id: int):
    user = users.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.put("/users/{user_id}", response_model=User)
def update_user(user_id: int, user_update: UserUpdate):
    existing_user = users.get(user_id)
    if not existing_user:
        raise HTTPException(status_code=404, detail="User not found")

    updated_user = User(
        id=user_id,
        first_name=user_update.first_name,
        last_name=user_update.last_name,
        department=user_update.department,
    )

    users[user_id] = updated_user
    return updated_user


@app.delete("/users/{user_id}")
def delete_user(user_id: int):
    if user_id not in users:
        raise HTTPException(status_code=404, detail="User not found")

    del users[user_id]
    return {"message": f"User {user_id} deleted successfully"}