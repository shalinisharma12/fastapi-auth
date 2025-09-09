from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from passlib.context import CryptContext



app = FastAPI(title="Authenticated FastAPI App")


class User(BaseModel):
    username: str
    password: str

user_db = []

# set up password hashing and verification
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
def hash_password():
    pass




@app.post("/register")
def register_user(user: User):
    if any(u for u in user_db if u["username"] == user.username):
        raise HTTPException(status_code=400, detail="User already exists")
    user_dict = {
        "username": user.username,
        "password": user.password
    }
    user_db.append(user_dict)
    return {"message": f"User {user.username} registered successfully."}
