from sqlalchemy.orm import Session
from app.models import Portfolio, Holding
from app.services.analytics_service import calculate_portfolio_performance


def generate_portfolio_report(db: Session, portfolio_id: int):

    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id
    ).first()

    if not portfolio:
        return None

    performance = calculate_portfolio_performance(
        db, portfolio_id
    )

    return {
        "report_title": "Investment Portfolio Performance Report",
        "portfolio_name": portfolio.name,
        "portfolio_id": portfolio.id,
        "cash_balance": portfolio.cash_balance,
        "total_invested": performance["total_invested"],
        "current_value": performance["current_value"],
        "total_profit_loss": performance["total_profit_loss"],
        "return_percentage": performance["return_percentage"],
        "holdings": performance["holdings"]
    }