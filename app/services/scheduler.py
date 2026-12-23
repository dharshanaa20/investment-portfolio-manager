from datetime import date
from app.database import SessionLocal
from app.models import Stock, StockPrice
from app.services.stock_service import get_stock_data


def update_all_stock_prices():
    db = SessionLocal()

    try:
        stocks = db.query(Stock).all()

        for stock in stocks:
            data = get_stock_data(stock.symbol)

            if data is None:
                continue

            stock.current_price = data["current_price"]

            today = date.today()

            existing = db.query(StockPrice).filter(
                StockPrice.stock_id == stock.id,
                StockPrice.date == today
            ).first()

            if not existing:
                price_record = StockPrice(
                    stock_id=stock.id,
                    price=data["current_price"],
                    open_price=data["open_price"],
                    high=data["high_price"],
                    low=data["low_price"],
                    close_price=data["current_price"],
                    volume=data["volume"],
                    date=today
                )

                db.add(price_record)

        db.commit()

    finally:
        db.close()