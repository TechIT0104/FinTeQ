from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers import health, stocks, recommend, ipo, market, funds, auth, ml
from .routers.user import profiles as user_profiles
from .db.database import engine
from .db import models
import os
from dotenv import load_dotenv

app = FastAPI(title="InvestorPulse API", version="0.1.0")

load_dotenv()  # Load environment variables from a .env file if present

allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:3001").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(stocks.router, prefix="/api/stocks", tags=["stocks"]) 
app.include_router(recommend.router, prefix="/api", tags=["recommendations"]) 
app.include_router(ipo.router, prefix="/api", tags=["ipo"]) 
app.include_router(market.router, prefix="/api", tags=["market"]) 
app.include_router(funds.router, prefix="/api", tags=["funds"]) 
app.include_router(auth.router)
app.include_router(ml.router)
app.include_router(user_profiles.router)

# Create tables on startup (simple MVP; replace with migrations in prod)
@app.on_event("startup")
def on_startup():
    models.Base.metadata.create_all(bind=engine)
