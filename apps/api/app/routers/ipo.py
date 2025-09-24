from fastapi import APIRouter
from pydantic import BaseModel
from typing import List
import httpx
from bs4 import BeautifulSoup  # type: ignore
from ..services.cache import cache

router = APIRouter()

CHITTOR_URL = "https://www.chittorgarh.com/ipo/ipo_dashboard.asp"

class IPOItem(BaseModel):
    company: str
    open: str | None = None
    close: str | None = None
    status: str | None = None
    price_band: str | None = None

class IPOSummary(BaseModel):
    upcoming: List[IPOItem]
    current: List[IPOItem]
    closed: List[IPOItem]


def _parse_table(table) -> List[IPOItem]:
    out: List[IPOItem] = []
    if not table:
        return out
    headers = [th.get_text(strip=True).lower() for th in table.select("thead th")]
    for tr in table.select("tbody tr"):
        tds = [td.get_text(strip=True) for td in tr.find_all("td")]
        if not tds:
            continue
        row = dict(zip(headers, tds))
        item = IPOItem(
            company=row.get("company name") or row.get("issue company") or tds[0],
            open=row.get("open"),
            close=row.get("close"),
            status=row.get("status") or row.get("phase"),
            price_band=row.get("price band"),
        )
        out.append(item)
    return out


@router.get("/ipo/summary", response_model=IPOSummary)
async def ipo_summary():
    cached = cache.get("ipo:summary")
    if cached:
        return cached
    try:
        async with httpx.AsyncClient(headers={"User-Agent": "InvestorPulse/1.0"}, timeout=20) as client:
            r = await client.get(CHITTOR_URL)
            r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")

        # The page has multiple widgets; pick common ones by heading text
        sections = {h.get_text(strip=True).lower(): h for h in soup.select("h2, h3")}

        def table_after(heading: str):
            h = None
            for k, v in sections.items():
                if heading in k:
                    h = v
                    break
            if not h:
                return None
            tbl = h.find_next("table")
            return tbl

        upcoming_tbl = table_after("upcoming")
        current_tbl = table_after("current") or table_after("active")
        closed_tbl = table_after("closed") or table_after("recently listed")

        data = IPOSummary(
            upcoming=_parse_table(upcoming_tbl),
            current=_parse_table(current_tbl),
            closed=_parse_table(closed_tbl),
        ).model_dump()
        cache.set("ipo:summary", data, ttl=1800)
        return data
    except Exception:
        # Fallback to empty data if source is unreachable or parsing fails
        data = IPOSummary(upcoming=[], current=[], closed=[]).model_dump()
        cache.set("ipo:summary", data, ttl=300)
        return data
