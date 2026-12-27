
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from pathlib import Path

from .database import init_db, portfolio_items, add_holding, delete_holding
from .services.market import (
    history,
    quote,
    candles_json,
    history_by_year_month,
    available_history_years,
    search_stocks,
    resolve_symbol
)
from .services import intelligence as ml
from .services.news_sentiment import fetch as sentiment_news
from .config import settings

app = FastAPI(title="MarketPulse Advanced AI & ML", version="2.2")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.on_event("startup")
def startup():
    init_db()


def run(fn, *args):
    try:
        return fn(*args)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


class Symbols(BaseModel):
    symbols: list[str] = Field(min_length=2, max_length=20)


class Holding(BaseModel):
    symbol: str
    quantity: float = Field(gt=0)
    avg_price: float = Field(gt=0)


class ChatQuestion(BaseModel):
    question: str
    symbol: str


@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "version": "2.2",
        "data_source": "Yahoo Finance via yfinance"
    }


# STOCK SEARCH
@app.get("/api/search")
def stock_search(q: str, limit: int = 10):
    if len(q.strip()) < 2:
        return {"results": []}

    if limit < 1 or limit > 20:
        raise HTTPException(
            status_code=400,
            detail="Limit must be between 1 and 20"
        )

    return {
        "results": run(search_stocks, q, limit)
    }


# STOCK SYMBOL RESOLUTION
@app.get("/api/resolve")
def resolve_stock(q: str):
    if not q.strip():
        raise HTTPException(
            status_code=400,
            detail="Enter a stock name or symbol."
        )

    return {
        "symbol": run(resolve_symbol, q)
    }


@app.get("/api/stocks/{symbol}")
def stock(symbol: str):
    return run(quote, symbol)


@app.get("/api/stocks/{symbol}/history")
def stock_history(symbol: str, period: str = "1y"):
    if period not in {"1mo", "3mo", "6mo", "1y", "2y", "5y", "max"}:
        raise HTTPException(400, "Unsupported period")

    return {
        "symbol": symbol.upper(),
        "candles": run(lambda: candles_json(history(symbol, period)))
    }


@app.get("/api/stocks/{symbol}/history/years")
def stock_history_years(symbol: str):
    years = run(available_history_years, symbol)

    return {
        "symbol": symbol.upper(),
        "years": years
    }


@app.get("/api/stocks/{symbol}/history/monthly")
def stock_history_monthly(symbol: str, year: int, month: int):
    if month < 1 or month > 12:
        raise HTTPException(400, "Month must be between 1 and 12")

    if year < 1900 or year > 2100:
        raise HTTPException(400, "Invalid year")

    df = run(history_by_year_month, symbol, year, month)
    candles = candles_json(df)

    return {
        "symbol": symbol.upper(),
        "year": year,
        "month": month,
        "records": candles,
        "total_trading_days": len(candles)
    }


@app.get("/api/stocks/{symbol}/technical")
def technical(symbol: str):
    return run(ml.technical, symbol)


@app.get("/api/stocks/{symbol}/risk")
def risk(symbol: str):
    return run(ml.risk, symbol)


@app.get("/api/stocks/{symbol}/prediction")
def prediction(symbol: str):
    return run(ml.prediction, symbol)


@app.get("/api/stocks/{symbol}/anomaly")
def anomaly(symbol: str):
    return run(ml.anomaly, symbol)


@app.get("/api/stocks/{symbol}/regime")
def regime(symbol: str):
    return run(ml.regime, symbol)


@app.get("/api/stocks/{symbol}/sentiment")
def sentiment(symbol: str):
    return run(sentiment_news, symbol)


@app.post("/api/compare")
def compare(body: Symbols):
    return run(ml.compare, body.symbols)


@app.post("/api/clustering")
def clustering(body: Symbols):
    return run(ml.clustering, body.symbols)


@app.get("/api/portfolio")
def get_portfolio():
    items = portfolio_items()
    enriched = []
    total = 0
    cost = 0

    for x in items:
        try:
            q = quote(x["symbol"])
            value = q["price"] * x["quantity"]
            invested = x["avg_price"] * x["quantity"]

            enriched.append({
                **x,
                "current_price": q["price"],
                "market_value": round(value, 2),
                "pnl": round(value - invested, 2)
            })

            total += value
            cost += invested

        except Exception as e:
            enriched.append({**x, "error": str(e)})

    return {
        "holdings": enriched,
        "market_value": round(total, 2),
        "invested": round(cost, 2),
        "pnl": round(total - cost, 2),
        "pnl_pct": round((total / cost - 1) * 100, 2) if cost else 0,
        "note": "Portfolio estimates use latest available provider prices, which may be delayed."
    }


@app.post("/api/portfolio")
def create_holding(body: Holding):
    add_holding(body.symbol, body.quantity, body.avg_price)

    return {
        "status": "added",
        "holdings": portfolio_items()
    }


@app.delete("/api/portfolio/{item_id}")
def remove_holding(item_id: int):
    delete_holding(item_id)
    return {"status": "deleted"}


@app.post("/api/chat")
def chat(body: ChatQuestion):
    q = run(quote, body.symbol)
    tech = run(ml.technical, body.symbol)
    risk_data = run(ml.risk, body.symbol)
    news = run(sentiment_news, body.symbol)

    question = body.question.lower()

    if any(w in question for w in ["risk", "volatile", "drawdown"]):
        answer = (
            f"{body.symbol.upper()} has historical annualized volatility "
            f"of {risk_data['annualized_volatility_pct']}% and maximum "
            f"drawdown of {risk_data['max_drawdown_pct']}% in the sampled period."
        )

    elif any(w in question for w in ["rsi", "macd", "technical", "indicator"]):
        answer = (
            f"Technical snapshot: RSI(14) {tech['rsi14']}, "
            f"MACD {tech['macd']}, signal {tech['macd_signal']}, "
            f"SMA20 {tech['sma20']}."
        )

    elif any(w in question for w in ["news", "sentiment", "headline"]):
        answer = (
            f"Retrieved {len(news['articles'])} headlines. "
            f"Keyword sentiment counts: {news['counts']}. "
            f"Average score: {news['average_sentiment']}."
        )

    else:
        answer = (
            f"{body.symbol.upper()} latest available price is "
            f"₹{q['price']:.2f}, change {q['change_pct']:.2f}% "
            f"versus previous close. Ask about risk, technical indicators "
            f"or retrieved news for more detail."
        )

    return {
        "answer": answer,
        "grounding": {
            "quote": q,
            "technical": tech,
            "risk": risk_data,
            "news_counts": news["counts"]
        },
        "disclaimer": "Educational information only; not investment advice."
    }


frontend = Path(settings.frontend_dir)

if frontend.exists():
    app.mount(
        "/",
        StaticFiles(directory=frontend, html=True),
        name="frontend"
    )
