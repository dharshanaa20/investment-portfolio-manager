
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Stock
from app.schemas import StockCreate, StockResponse
from app.services.stock_service import (
    get_stock_data,
    save_stock_history
)
from app.routers.auth import get_current_user


router = APIRouter(
    prefix="/stocks",
    tags=["Stocks"]
)


@router.post("/", response_model=StockResponse)
def create_stock(
    stock: StockCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    existing_stock = db.query(Stock).filter(
        Stock.symbol == stock.symbol.upper()
    ).first()

    if existing_stock:
        raise HTTPException(
            status_code=400,
            detail="Stock already exists"
        )

    new_stock = Stock(
        symbol=stock.symbol.upper(),
        name=stock.name,
        sector=stock.sector,
        current_price=stock.current_price
    )

    db.add(new_stock)
    db.commit()
    db.refresh(new_stock)

    return new_stock


@router.get("/", response_model=list[StockResponse])
def get_stocks(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    return db.query(Stock).all()


@router.get("/market-data/{symbol}")
def get_market_data(
    symbol: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    stock = db.query(Stock).filter(
        Stock.symbol == symbol.upper()
    ).first()

    if not stock:
        raise HTTPException(
            status_code=404,
            detail="Stock not found in database. Add the stock first."
        )

    data = get_stock_data(symbol)

    if data is None:
        raise HTTPException(
            status_code=503,
            detail="Valid market data is currently unavailable. Please try again later."
        )

    try:
        stock.current_price = data["current_price"]
        stock.previous_close = data["previous_close"]

        db.commit()
        db.refresh(stock)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to update stock price in the database."
        )

    return {
        "message": "Stock price updated successfully",
        **data
    }


@router.post("/history/{symbol}")
def save_historical_prices(
    symbol: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    result = save_stock_history(db, symbol)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Stock not found in database. Add the stock first."
        )

    return {
        "message": "Historical prices saved successfully",
        "records_saved": result
    }


@router.get("/{stock_id}", response_model=StockResponse)
def get_stock(
    stock_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    stock = db.query(Stock).filter(
        Stock.id == stock_id
    ).first()

    if not stock:
        raise HTTPException(
            status_code=404,
            detail="Stock not found"
        )

    return stock