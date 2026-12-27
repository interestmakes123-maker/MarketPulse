
import yfinance as yf
import pandas as pd
import numpy as np
import calendar
from datetime import datetime, timezone, date, timedelta


def search_stocks(query, limit=10):
    """Search Yahoo Finance for NSE-listed stocks."""
    query = query.strip()

    if not query:
        return []

    try:
        result = yf.Search(query, max_results=limit)
        quotes = result.quotes or []

        stocks = []

        for item in quotes:
            symbol = item.get("symbol", "")
            exchange = item.get("exchange", "")
            quote_type = item.get("quoteType", "")

            if not symbol.endswith(".NS"):
                continue

            if quote_type and quote_type != "EQUITY":
                continue

            stocks.append({
                "symbol": symbol,
                "name": (
                    item.get("longname")
                    or item.get("shortname")
                    or symbol
                ),
                "exchange": exchange
            })

        return stocks[:limit]

    except Exception as e:
        raise ValueError(f"Stock search failed: {str(e)}")


def resolve_symbol(symbol):
    """Convert a company name into an NSE ticker when possible."""
    value = symbol.strip().upper()

    if not value:
        raise ValueError("Please enter a stock name or symbol.")

    if value.endswith(".NS") or value.startswith("^"):
        return value

    # A ticker without spaces is treated as an NSE symbol.
    if " " not in value:
        return value + ".NS"

    matches = search_stocks(symbol, limit=10)

    if not matches:
        raise ValueError(
            f"No NSE stock found for '{symbol}'. "
            "Try searching by company name or ticker."
        )

    # Prefer a close company-name match.
    query = symbol.lower()

    for stock in matches:
        if stock["name"].lower() == query:
            return stock["symbol"]

    return matches[0]["symbol"]


def symbol_yahoo(symbol):
    return resolve_symbol(symbol)


def history(symbol, period="2y", interval="1d"):
    ticker = symbol_yahoo(symbol)

    df = yf.download(
        ticker,
        period=period,
        interval=interval,
        auto_adjust=True,
        progress=False
    )

    if df is None or df.empty:
        raise ValueError(
            f"No market history found for {symbol}. "
            "Check the NSE symbol or try again later."
        )

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df = df.rename(columns=str.lower)

    required = ["open", "high", "low", "close", "volume"]
    df = df[[c for c in required if c in df.columns]]
    df = df.dropna(subset=["close"])
    df.index = pd.to_datetime(df.index)

    return df


def history_range(symbol, start_date, end_date):
    ticker = symbol_yahoo(symbol)

    start = pd.to_datetime(start_date)
    end = pd.to_datetime(end_date) + pd.Timedelta(days=1)

    df = yf.download(
        ticker,
        start=start,
        end=end,
        interval="1d",
        auto_adjust=True,
        progress=False
    )

    if df is None or df.empty:
        raise ValueError(
            f"No historical data found for {symbol} "
            f"between {start_date} and {end_date}."
        )

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df = df.rename(columns=str.lower)

    required = ["open", "high", "low", "close", "volume"]
    df = df[[c for c in required if c in df.columns]]
    df = df.dropna(subset=["close"])
    df.index = pd.to_datetime(df.index)

    return df


def history_by_year_month(symbol, year, month):
    year = int(year)
    month = int(month)

    if month < 1 or month > 12:
        raise ValueError("Month must be between 1 and 12.")

    start_date = date(year, month, 1)

    last_day = calendar.monthrange(year, month)[1]
    end_date = date(year, month, last_day)

    if start_date > datetime.now().date():
        raise ValueError("The selected month is in the future.")

    return history_range(
        symbol,
        start_date.isoformat(),
        end_date.isoformat()
    )


def available_history_years(symbol):
    df = history(symbol, period="max")

    years = sorted(
        set(int(year) for year in df.index.year),
        reverse=True
    )

    return years


def quote(symbol):
    ticker = symbol_yahoo(symbol)
    df = history(ticker, "5d")

    last = float(df.close.iloc[-1])
    prev = float(df.close.iloc[-2]) if len(df) > 1 else last

    return {
        "symbol": ticker,
        "price": last,
        "previous_close": prev,
        "change": last - prev,
        "change_pct": ((last / prev) - 1) * 100 if prev else 0,
        "date": df.index[-1].strftime("%Y-%m-%d"),
        "data_note": (
            "Yahoo Finance via yfinance; may be delayed or "
            "end-of-day, not an exchange-certified live feed."
        )
    }


def candles_json(df):
    out = []

    for idx, row in df.iterrows():
        out.append({
            "date": idx.strftime("%Y-%m-%d"),
            **{
                k: float(row[k]) if pd.notna(row[k]) else None
                for k in ["open", "high", "low", "close", "volume"]
                if k in row
            }
        })

    return out
