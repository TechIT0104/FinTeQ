from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from ...db.database import get_session
from ...db import models
from ...db.mongo import get_mongo

router = APIRouter(prefix="/api/user", tags=["user"])

class ProfilePayload(BaseModel):
    email: str
    risk: Optional[int] = 3
    horizon: Optional[str] = 'medium'
    sectors: Optional[list[str]] = []

@router.post("/upsert-profile")
def upsert_profile(payload: ProfilePayload, db: Session = Depends(get_session)):
    # Prefer MongoDB if configured
    _, mdb = get_mongo()
    if mdb:
        users = mdb["users"]
        profiles = mdb["profiles"]
        user = users.find_one({"email": payload.email})
        if not user:
            users.insert_one({"email": payload.email, "display_name": payload.email})
            user = users.find_one({"email": payload.email})
        sstr = ",".join(payload.sectors or [])
        profiles.update_one(
            {"email": payload.email},
            {"$set": {"risk": payload.risk or 3, "horizon": payload.horizon or 'medium', "sectors": sstr}},
            upsert=True,
        )
        return {"ok": True, "user_id": str(user.get("_id"))}
    # Fallback to SQLAlchemy
    user = db.query(models.User).filter(models.User.email == payload.email).first()
    if not user:
        user = models.User(email=payload.email, display_name=payload.email)
        db.add(user)
        db.commit()
        db.refresh(user)
    prof = db.query(models.UserProfile).filter(models.UserProfile.user_id == user.id).first()
    sstr = ",".join(payload.sectors or [])
    if not prof:
        prof = models.UserProfile(user_id=user.id, risk=payload.risk or 3, horizon=payload.horizon or 'medium', sectors=sstr)
        db.add(prof)
    else:
        prof.risk = payload.risk or prof.risk
        prof.horizon = payload.horizon or prof.horizon
        prof.sectors = sstr
    db.commit()
    return {"ok": True, "user_id": user.id}

class WatchlistPayload(BaseModel):
    email: str
    symbol: str

@router.post("/watchlist/add")
def add_watch(payload: WatchlistPayload, db: Session = Depends(get_session)):
    _, mdb = get_mongo()
    if mdb:
        users = mdb["users"]
        wl = mdb["watchlist"]
        user = users.find_one({"email": payload.email})
        if not user:
            raise HTTPException(404, "user not found")
        wl.update_one({"email": payload.email}, {"$addToSet": {"symbols": payload.symbol}}, upsert=True)
        return {"ok": True}
    user = db.query(models.User).filter(models.User.email == payload.email).first()
    if not user:
        raise HTTPException(404, "user not found")
    existing = db.query(models.WatchlistItem).filter(models.WatchlistItem.user_id == user.id, models.WatchlistItem.symbol == payload.symbol).first()
    if existing:
        return {"ok": True}
    item = models.WatchlistItem(user_id=user.id, symbol=payload.symbol)
    db.add(item)
    db.commit()
    return {"ok": True}

@router.get("/watchlist")
def list_watch(email: str, db: Session = Depends(get_session)):
    _, mdb = get_mongo()
    if mdb:
        doc = mdb["watchlist"].find_one({"email": email})
        return {"symbols": doc.get("symbols", []) if doc else []}
    user = db.query(models.User).filter(models.User.email == email).first()
    if not user:
        raise HTTPException(404, "user not found")
    items = db.query(models.WatchlistItem).filter(models.WatchlistItem.user_id == user.id).all()
    return {"symbols": [i.symbol for i in items]}
