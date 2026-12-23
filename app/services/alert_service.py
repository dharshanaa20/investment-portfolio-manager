from sqlalchemy.orm import Session
from app.models import Stock


def check_price_alerts(db: Session):

    stocks = db.query(Stock).all()

    alerts = []

    for stock in stocks:

        if stock.current_price <= 0:
            continue

        if stock.previous_close and stock.previous_close > 0:

            change = (
                (stock.current_price - stock.previous_close)
                / stock.previous_close
            ) * 100

            if abs(change) >= 5:

                alerts.append({
                    "symbol": stock.symbol,
                    "current_price": stock.current_price,
                    "previous_close": stock.previous_close,
                    "percentage_change": round(change, 2),
                    "message": (
                        f"{stock.symbol} price changed by "
                        f"{round(change, 2)}%"
                    )
                })

    return alerts