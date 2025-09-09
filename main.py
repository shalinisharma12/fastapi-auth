from datetime import datetime, timedelta, timezone

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from passlib.context import CryptContext
from jose import jwt, JWTError

app = FastAPI(
    title="FastAPI with authentication and authorisation"
)

@app.get("/")
def root():
    return {"message": "Hello from FastAPI app!"}


users_db = []

class User(BaseModel):
    username: str
    password: str

# password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password, hashed_password) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


# jwt settings
SECRET_KEY = "mysupersecretkey"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_access_token(data, expires_delta):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + expires_delta
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, ALGORITHM)



@app.post("/register")
def register_user(user: User):
    if any(u["username"] == user.username for u in users_db):
        raise HTTPException(status_code=400, detail="User already exists")
    user_dict = {
        "username": user.username,
        "password": hash_password(user.password)
    }
    users_db.append(user_dict)
    print(f"========db======== :   {users_db}")
    return {"message": f"User {user.username} registered successfully"}


@app.post("/login")
def login_user(user: User):
    stored_user = next((u for u in users_db if u["username"] == user.username), None)
    if not stored_user:
        raise HTTPException(status_code=400, detail="Invalid username")
    if not verify_password(plain_password=user.password, hashed_password=stored_user["password"]):
        raise HTTPException(status_code=400, detail="Invalid password")
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    data={"sub": user.username}
    access_token = create_access_token(data=data, expires_delta=access_token_expires)
    print(f"=====access token created successfully====: {access_token}")
    return {"message": f"Welcome back {user.username}", "access_token": access_token, "token_type": "bearer"}
