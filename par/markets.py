"""Delayed market quotes for the ticker tape, via Yahoo Finance (yfinance)."""
import math

import streamlit as st

# Yahoo symbol -> label on the tape.
TAPE = {
    "^GSPC": "S&P 500",
    "^IXIC": "NASDAQ",
    "^DJI": "DOW",
    "^TNX": "10Y YIELD",
    "GS": "GS",
    "JPM": "JPM",
    "MS": "MS",
    "BX": "BX",
    "KKR": "KKR",
    "NVDA": "NVDA",
    "AAPL": "AAPL",
    "MSFT": "MSFT",
    "BTC-USD": "BTC",
}
YIELDS = {"^TNX"}  # quoted in percent; change shown in basis points


@st.cache_data(ttl=300, show_spinner=False)
def get_quotes():
    """Returns [dict(label, price, change, pct, is_yield)], or [] if Yahoo can't be reached."""
    try:
        import yfinance as yf

        closes = yf.download(list(TAPE), period="5d", interval="1d", progress=False,
                             auto_adjust=False, timeout=6)["Close"]
    except Exception:
        return []
    quotes = []
    for symbol, label in TAPE.items():
        if symbol not in closes:
            continue
        series = closes[symbol].dropna()
        if len(series) < 2:
            continue
        price, prev = float(series.iloc[-1]), float(series.iloc[-2])
        if math.isnan(price) or not prev:
            continue
        quotes.append({"label": label, "price": price, "change": price - prev,
                       "pct": 100 * (price - prev) / prev, "is_yield": symbol in YIELDS})
    return quotes
