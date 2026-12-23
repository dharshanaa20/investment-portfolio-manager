from sqlalchemy.orm import Session
from app.models import Portfolio, Holding


def calculate_portfolio_performance(
    db: Session,
    portfolio_id: int
):
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id
    ).first()

    if not portfolio:
        return None

    holdings = db.query(Holding).filter(
        Holding.portfolio_id == portfolio_id
    ).all()

    total_invested = 0
    current_value = 0
    holding_details = []

    for holding in holdings:
        invested = holding.quantity * holding.average_cost

        market_price = holding.stock.current_price
        current = holding.quantity * market_price

        profit_loss = current - invested

        total_invested += invested
        current_value += current

        holding_details.append({
            "stock": holding.stock.symbol,
            "quantity": holding.quantity,
            "average_cost": holding.average_cost,
            "current_price": market_price,
            "current_value": current,
            "profit_loss": profit_loss
        })

    total_profit_loss = current_value - total_invested

    return {
        "portfolio_id": portfolio.id,
        "portfolio_name": portfolio.name,
        "total_invested": total_invested,
        "current_value": current_value,
        "cash_balance": portfolio.cash_balance,
        "total_profit_loss": total_profit_loss,
        "return_percentage": (
            (total_profit_loss / total_invested) * 100
            if total_invested > 0 else 0
        ),
        "holdings": holding_details
    }