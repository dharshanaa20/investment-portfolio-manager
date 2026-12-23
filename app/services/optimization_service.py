from sqlalchemy.orm import Session
from app.models import Portfolio, Holding


def optimize_portfolio(db: Session, portfolio_id: int):

    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id
    ).first()

    if not portfolio:
        return None

    holdings = db.query(Holding).filter(
        Holding.portfolio_id == portfolio_id
    ).all()

    if not holdings:
        return {
            "portfolio_id": portfolio_id,
            "message": "No holdings available for optimization."
        }

    total_value = sum(
        holding.quantity * holding.stock.current_price
        for holding in holdings
    )

    if total_value <= 0:
        return {
            "portfolio_id": portfolio_id,
            "message": "Portfolio value must be greater than zero."
        }

    recommendations = []

    for holding in holdings:

        current_value = (
            holding.quantity * holding.stock.current_price
        )

        weight = (current_value / total_value) * 100

        recommendations.append({
            "stock": holding.stock.symbol,
            "current_weight": round(weight, 2),
            "recommended_weight": round(100 / len(holdings), 2),
            "suggestion": (
                "Consider reducing concentration"
                if weight > 50
                else "Weight is within the suggested range"
            )
        })

    return {
        "portfolio_id": portfolio.id,
        "portfolio_name": portfolio.name,
        "recommendations": recommendations
    }