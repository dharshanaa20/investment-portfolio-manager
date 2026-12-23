from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Holding, Portfolio, Stock
from app.schemas import HoldingCreate, HoldingResponse
from app.routers.auth import get_current_user

router = APIRouter(
    prefix="/holdings",
    tags=["Holdings"]
)


@router.post("/", response_model=HoldingResponse)
def create_holding(
    holding: HoldingCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == holding.portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()

    if not portfolio:
        raise HTTPException(
            status_code=404,
            detail="Portfolio not found"
        )

    stock = db.query(Stock).filter(
        Stock.id == holding.stock_id
    ).first()

    if not stock:
        raise HTTPException(
            status_code=404,
            detail="Stock not found"
        )

    new_holding = Holding(
        portfolio_id=holding.portfolio_id,
        stock_id=holding.stock_id,
        quantity=holding.quantity,
        average_cost=holding.average_cost,
        current_value=holding.quantity * stock.current_price,
        profit_loss=(
            holding.quantity * stock.current_price
            - holding.quantity * holding.average_cost
        )
    )

    db.add(new_holding)
    db.commit()
    db.refresh(new_holding)

    return new_holding


@router.get("/", response_model=list[HoldingResponse])
def get_holdings(
    portfolio_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    portfolio = db.query(Portfolio).filter(
        Portfolio.id == portfolio_id,
        Portfolio.user_id == current_user.id
    ).first()

    if not portfolio:
        raise HTTPException(
            status_code=404,
            detail="Portfolio not found"
        )

    return db.query(Holding).filter(
        Holding.portfolio_id == portfolio_id
    ).all()