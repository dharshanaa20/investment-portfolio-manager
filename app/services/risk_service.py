import numpy as np
import pandas as pd
from sqlalchemy.orm import Session
from app.models import Portfolio, Holding, StockPrice


def calculate_portfolio_risk(db: Session, portfolio_id: int):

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
            "risk_level": "Not Available",
            "message": "No holdings available for risk assessment."
        }

    total_value = sum(
        holding.quantity * holding.stock.current_price
        for holding in holdings
    )

    if total_value <= 0:
        total_value = sum(
            holding.quantity * holding.average_cost
            for holding in holdings
        )

    if total_value <= 0:
        return {
            "portfolio_id": portfolio_id,
            "risk_level": "Not Available",
            "message": "Portfolio value must be greater than zero."
        }

    weighted_volatility = 0
    stock_details = []

    for holding in holdings:

        prices = db.query(StockPrice).filter(
            StockPrice.stock_id == holding.stock_id
        ).order_by(StockPrice.date.asc()).all()

        close_prices = [
            price.close_price if price.close_price is not None
            else price.price
            for price in prices
        ]

        close_prices = [
            price for price in close_prices if price and price > 0
        ]

        if len(close_prices) < 2:
            continue

        returns = pd.Series(close_prices).pct_change().dropna()

        volatility = float(
            returns.std() * np.sqrt(252) * 100
        )

        holding_value = (
            holding.quantity * holding.stock.current_price
        )

        if holding_value <= 0:
            holding_value = holding.quantity * holding.average_cost

        weight = holding_value / total_value

        weighted_volatility += volatility * weight

        stock_details.append({
            "symbol": holding.stock.symbol,
            "annualized_volatility": round(volatility, 2),
            "portfolio_weight": round(weight * 100, 2)
        })

    if not stock_details:
        return {
            "portfolio_id": portfolio_id,
            "risk_level": "Not Available",
            "message": "Insufficient historical price data."
        }

    if weighted_volatility < 15:
        risk_level = "Low"
    elif weighted_volatility < 30:
        risk_level = "Moderate"
    else:
        risk_level = "High"

    return {
        "portfolio_id": portfolio_id,
        "portfolio_name": portfolio.name,
        "risk_level": risk_level,
        "annualized_volatility": round(weighted_volatility, 2),
        "stocks_analyzed": stock_details
    }