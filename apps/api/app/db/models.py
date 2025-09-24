from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship, Mapped, mapped_column
from .database import Base
import datetime as dt
from passlib.hash import bcrypt

class User(Base):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String, unique=True, index=True)
    display_name: Mapped[str] = mapped_column(String, default="")
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=dt.datetime.utcnow)
    profiles = relationship("UserProfile", back_populates="user")
    watchlists = relationship("WatchlistItem", back_populates="user")

class UserCredential(Base):
    __tablename__ = 'user_credentials'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'), index=True)
    password_hash: Mapped[str] = mapped_column(String)

    @staticmethod
    def hash_password(password: str) -> str:
        return bcrypt.hash(password)

    @staticmethod
    def verify(password: str, password_hash: str) -> bool:
        return bcrypt.verify(password, password_hash)

class UserProfile(Base):
    __tablename__ = 'user_profiles'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    risk: Mapped[int] = mapped_column(Integer, default=3)
    horizon: Mapped[str] = mapped_column(String, default='medium')
    sectors: Mapped[str] = mapped_column(String, default='')  # comma-separated
    user = relationship("User", back_populates="profiles")

class WatchlistItem(Base):
    __tablename__ = 'watchlist_items'
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    symbol: Mapped[str] = mapped_column(String, index=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=dt.datetime.utcnow)
    user = relationship("User", back_populates="watchlists")
