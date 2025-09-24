from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from ..db.database import get_session
from ..db import models

router = APIRouter(prefix="/api/auth", tags=["auth"])


class SignupPayload(BaseModel):
    email: str
    password: str
    display_name: str | None = None


@router.post("/signup")
def signup(payload: SignupPayload, db: Session = Depends(get_session)):
    user = db.query(models.User).filter(models.User.email == payload.email).first()
    if user:
        raise HTTPException(400, "Email already registered")
    user = models.User(email=payload.email, display_name=payload.display_name or payload.email)
    db.add(user)
    db.commit()
    db.refresh(user)
    cred = models.UserCredential(user_id=user.id, password_hash=models.UserCredential.hash_password(payload.password))
    db.add(cred)
    db.commit()
    return {"ok": True, "user": {"id": user.id, "email": user.email, "display_name": user.display_name}}


class LoginPayload(BaseModel):
    email: str
    password: str


@router.post("/login")
def login(payload: LoginPayload, db: Session = Depends(get_session)):
    user = db.query(models.User).filter(models.User.email == payload.email).first()
    if not user:
        raise HTTPException(401, "Invalid credentials")
    cred = db.query(models.UserCredential).filter(models.UserCredential.user_id == user.id).first()
    if not cred or not models.UserCredential.verify(payload.password, cred.password_hash):
        raise HTTPException(401, "Invalid credentials")
    return {"ok": True, "user": {"id": user.id, "email": user.email, "display_name": user.display_name}}
