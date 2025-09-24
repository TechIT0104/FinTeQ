import httpx
from typing import List
from xml.etree import ElementTree as ET
from urllib.parse import quote_plus

try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
except Exception:  # pragma: no cover
    SentimentIntensityAnalyzer = None  # type: ignore

UA = {"User-Agent": "InvestorPulse/1.0 (+https://example.com)"}


async def google_news_headlines(symbol: str, lookback_days: int = 7) -> List[str]:
    q = f"{symbol} stock when:{lookback_days}d"
    url = (
        "https://news.google.com/rss/search?"
        f"q={quote_plus(q)}&hl=en-IN&gl=IN&ceid=IN:en"
    )
    async with httpx.AsyncClient(headers=UA, timeout=10) as client:
        r = await client.get(url)
        r.raise_for_status()
        text = r.text
    try:
        root = ET.fromstring(text)
        titles: List[str] = []
        for item in root.iter("item"):
            title_el = item.find("title")
            if title_el is not None and title_el.text:
                titles.append(title_el.text)
        return titles[:50]
    except Exception:
        return []


async def sentiment_score(symbol: str) -> float:
    """Return average VADER compound score in [-1, 1]. Falls back to 0 if unavailable."""
    if SentimentIntensityAnalyzer is None:
        return 0.0
    headlines = await google_news_headlines(symbol)
    if not headlines:
        return 0.0
    analyzer = SentimentIntensityAnalyzer()
    scores = [analyzer.polarity_scores(h)["compound"] for h in headlines]
    if not scores:
        return 0.0
    return sum(scores) / len(scores)
