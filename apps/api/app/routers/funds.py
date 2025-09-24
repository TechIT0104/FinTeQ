from fastapi import APIRouter
from pydantic import BaseModel
from typing import List
import httpx
import datetime as dt
from ..services.cache import cache

router = APIRouter()

# AMFI NAV data CSV endpoint (daily). We will fetch last 60 days and parse minimal fields.
AMFI_CSV_URL = "https://www.amfiindia.com/spages/NAVAll.txt"

CURATED = [
    {"code": "120503", "name": "UTI Nifty 50 Index Fund - Direct"},
    {"code": "120585", "name": "Nippon India Nifty 50 BeES"},
    {"code": "143114", "name": "Mirae Asset Large Cap - Direct"},
]

class FundItem(BaseModel):
    code: str
    name: str
    nav: float
    ret_1m: float
    ret_3m: float

class FundsList(BaseModel):
    items: List[FundItem]


def parse_nav_lines(text: str):
    # AMFI NAVAll is pipe-delimited; ignore header until "Scheme Code" line
    lines = [ln for ln in text.splitlines() if ln.strip()]
    start = 0
    for i, ln in enumerate(lines):
        if ln.startswith("Scheme Code"):
            start = i + 1
            break
    rows = []
    for ln in lines[start:]:
        parts = [p.strip() for p in ln.split(";")]
        if len(parts) < 6:
            # Try pipe delimiter variant
            parts = [p.strip() for p in ln.split("|")]
        if len(parts) < 6:
            continue
        code = parts[0]
        name = parts[3]
        date = parts[5]
        nav = parts[4]
        rows.append((code, name, date, nav))
    return rows


@router.get("/funds/list", response_model=FundsList)
async def funds_list():
    cached = cache.get("funds:list")
    if cached:
        return cached
    try:
        async with httpx.AsyncClient(headers={"User-Agent": "InvestorPulse/1.0"}, timeout=20) as client:
            r = await client.get(AMFI_CSV_URL)
            r.raise_for_status()
        rows = parse_nav_lines(r.text)
        # Build history mapping by code: list of (date, nav)
        from collections import defaultdict
        hist = defaultdict(list)
        for code, _name, date, nav in rows:
            try:
                navf = float(nav)
            except Exception:
                continue
            hist[code].append((date, navf))
        items: List[FundItem] = []
        for cur in CURATED:
            code = cur["code"]
            name = cur["name"]
            series = sorted(hist.get(code, []), key=lambda x: x[0])
            if not series:
                continue
            nav = series[-1][1]
            # approximate 1M/3M using last ~21/~63 trading days
            def ret(days):
                if len(series) <= days:
                    return 0.0
                past = series[-days-1][1]
                return (nav - past) / past * 100 if past else 0.0
            items.append(FundItem(code=code, name=name, nav=round(nav,2), ret_1m=round(ret(21),2), ret_3m=round(ret(63),2)))
        data = FundsList(items=items).model_dump()
        cache.set("funds:list", data, ttl=86400)
        return data
    except Exception:
        data = FundsList(items=[]).model_dump()
        cache.set("funds:list", data, ttl=300)
        return data
