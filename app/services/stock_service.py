
from sqlalchemy.orm import Session
from app.models import Stock, StockPrice

import yfinance as yf
import math


def get_stock_data(symbol: str):
    stock = yf.Ticker(symbol.upper())
    history = stock.history(period="1mo")

    if history.empty:
        return None

    # Remove rows containing missing price information
    history = history.dropna(
        subset=["Close", "Open", "High", "Low", "Volume"]
    )

    if history.empty:
        return None

    latest = history.iloc[-1]

    current_price = float(latest["Close"])

    # Reject invalid prices
    if not math.isfinite(current_price) or current_price <= 0:
        return None

    previous_close = (
        float(history.iloc[-2]["Close"])
        if len(history) >= 2 else 0.0
    )

    if not math.isfinite(previous_close):
        previous_close = 0.0

    return {
        "symbol": symbol.upper(),
        "current_price": current_price,
        "previous_close": previous_close,
        "open_price": float(latest["Open"]),
        "high_price": float(latest["High"]),
        "low_price": float(latest["Low"]),
        "volume": int(latest["Volume"])
    }


def save_stock_history(db: Session, symbol: str):
    stock = db.query(Stock).filter(
        Stock.symbol == symbol.upper()
    ).first()

    if not stock:
        return None

    ticker = yf.Ticker(symbol.upper())
    history = ticker.history(period="1y")

    if history.empty:
        return 0

    history = history.dropna(
        subset=["Close", "Open", "High", "Low", "Volume"]
    )

    saved_count = 0

    try:
        for index, row in history.iterrows():

            values = [
                float(row["Close"]),
                float(row["Open"]),
                float(row["High"]),
                float(row["Low"]),
                float(row["Volume"])
            ]

            if not all(math.isfinite(value) for value in values):
                continue

            if values[0] <= 0:
                continue

            price_date = index.date()

            existing = db.query(StockPrice).filter(
                StockPrice.stock_id == stock.id,
                StockPrice.date == price_date
            ).first()

            if existing:
                continue

            price_record = StockPrice(
                stock_id=stock.id,
                price=values[0],
                open_price=values[1],
                high=values[2],
                low=values[3],
                close_price=values[0],
                volume=int(values[4]),
                date=price_date
            )

            db.add(price_record)
            saved_count += 1

        db.commit()

    except Exception:
        db.rollback()
        raise

    return saved_count
