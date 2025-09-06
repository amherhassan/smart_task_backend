from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr
from .db import db
from .security import hash_password, verify_password, create_token

router = APIRouter(prefix="/auth", tags=["auth"])

class RegisterIn(BaseModel):
    email: EmailStr
    password: str

class LoginIn(BaseModel):
    email: EmailStr
    password: str

@router.post("/register")
async def register(body: RegisterIn):
    exists = await db.users.find_one({"email": body.email})
    if exists:
        raise HTTPException(status_code=409, detail="Email already registered")
    user = {"email": body.email, "password": hash_password(body.password)}
    res = await db.users.insert_one(user)
    return {"message": "ok", "userId": str(res.inserted_id)}

@router.post("/login")
async def login(body: LoginIn):
    user = await db.users.find_one({"email": body.email})
    if not user or not verify_password(body.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_token(str(user["_id"]))
    return {"token": token}
