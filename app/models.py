from datetime import datetime, date

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Text,
    Boolean,
    DateTime,
    Date,
    ForeignKey
)
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(80), unique=True, nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    password_hash = Column(String(200), nullable=False)
    full_name = Column(String(100))
    currency = Column(String(10), default="USD")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    portfolios = relationship("Portfolio", back_populates="user")
    alerts = relationship("PriceAlert", back_populates="user")
    transactions = relationship("Transaction", back_populates="user")


class Stock(Base):
    __tablename__ = "stocks"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(20), unique=True, nullable=False)
    name = Column(String(200), nullable=False)
    sector = Column(String(100))
    industry = Column(String(100), nullable=True)

    current_price = Column(Float, default=0)
    previous_close = Column(Float, default=0)
    day_high = Column(Float, nullable=True)
    day_low = Column(Float, nullable=True)
    volume = Column(Integer, nullable=True)
    market_cap = Column(Float, nullable=True)
    pe_ratio = Column(Float, nullable=True)
    dividend_yield = Column(Float, nullable=True)

    last_updated = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    prices = relationship("StockPrice", back_populates="stock")
    holdings = relationship("Holding", back_populates="stock")
    alerts = relationship("PriceAlert", back_populates="stock")


class Portfolio(Base):
    __tablename__ = "portfolios"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String(100), nullable=False)
    description = Column(Text)
    total_value = Column(Float, default=0)
    cash_balance = Column(Float, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    user = relationship("User", back_populates="portfolios")
    holdings = relationship("Holding", back_populates="portfolio")
    performance_metrics = relationship(
        "PerformanceMetrics",
        back_populates="portfolio"
    )


class Holding(Base):
    __tablename__ = "holdings"

    id = Column(Integer, primary_key=True, index=True)
    portfolio_id = Column(Integer, ForeignKey("portfolios.id"))
    stock_id = Column(Integer, ForeignKey("stocks.id"))

    quantity = Column(Integer, default=0)
    average_cost = Column(Float, default=0)
    current_value = Column(Float, default=0)
    profit_loss = Column(Float, default=0)
    profit_loss_percentage = Column(Float, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    portfolio = relationship("Portfolio", back_populates="holdings")
    stock = relationship("Stock", back_populates="holdings")
    transactions = relationship("Transaction", back_populates="holding")


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    portfolio_id = Column(Integer, ForeignKey("portfolios.id"), nullable=False)
    holding_id = Column(Integer, ForeignKey("holdings.id"), nullable=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"), nullable=True)

    transaction_type = Column(String(50), nullable=False)
    quantity = Column(Integer, default=0)
    price = Column(Float, default=0)
    total_amount = Column(Float, default=0)
    commission = Column(Float, default=0)
    notes = Column(Text, nullable=True)

    transaction_date = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="transactions")
    portfolio = relationship("Portfolio")
    holding = relationship("Holding", back_populates="transactions")
    stock = relationship("Stock")


class StockPrice(Base):
    __tablename__ = "stock_prices"

    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"), nullable=False)

    price = Column(Float, nullable=False)
    high = Column(Float)
    low = Column(Float)
    open_price = Column(Float)
    close_price = Column(Float)
    volume = Column(Integer)

    date = Column(Date, default=date.today)
    created_at = Column(DateTime, default=datetime.utcnow)

    stock = relationship("Stock", back_populates="prices")


class PerformanceMetrics(Base):
    __tablename__ = "performance_metrics"

    id = Column(Integer, primary_key=True, index=True)
    portfolio_id = Column(
        Integer,
        ForeignKey("portfolios.id"),
        nullable=False
    )

    date = Column(Date, default=date.today)
    total_return = Column(Float, default=0)
    annualized_return = Column(Float, default=0)
    sharpe_ratio = Column(Float, default=0)
    volatility = Column(Float, default=0)
    max_drawdown = Column(Float, default=0)
    win_rate = Column(Float, default=0)

    created_at = Column(DateTime, default=datetime.utcnow)

    portfolio = relationship(
        "Portfolio",
        back_populates="performance_metrics"
    )


class PriceAlert(Base):
    __tablename__ = "price_alerts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    stock_id = Column(Integer, ForeignKey("stocks.id"), nullable=False)

    target_price = Column(Float, nullable=False)
    condition = Column(String(10), nullable=False)
    is_active = Column(Boolean, default=True)

    triggered_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="alerts")
    stock = relationship("Stock", back_populates="alerts")