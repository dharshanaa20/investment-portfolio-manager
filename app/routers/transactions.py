from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Transaction, Portfolio, Stock, Holding
from app.schemas import TransactionCreate, TransactionResponse
from app.routers.auth import get_current_user


router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"]
)


def update_portfolio_value(db: Session, portfolio: Portfolio):
    """
    Recalculate the portfolio value using cash and current holdings.
    """

    holdings = db.query(Holding).filter(
        Holding.portfolio_id == portfolio.id
    ).all()

    investment_value = 0

    for holding in holdings:
        stock = db.query(Stock).filter(
            Stock.id == holding.stock_id
        ).first()

        if stock:
            holding.current_value = (
                holding.quantity * stock.current_price
            )

            holding.profit_loss = (
                holding.current_value
                - (holding.quantity * holding.average_cost)
            )

            if holding.quantity * holding.average_cost > 0:
                holding.profit_loss_percentage = (
                    holding.profit_loss
                    / (holding.quantity * holding.average_cost)
                ) * 100
            else:
                holding.profit_loss_percentage = 0

            investment_value += holding.current_value

    portfolio.total_value = (
        portfolio.cash_balance + investment_value
    )


@router.post("/", response_model=TransactionResponse)
def create_transaction(
    transaction: TransactionCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    transaction_type = transaction.transaction_type.lower().strip()

    allowed_types = [
        "buy",
        "sell",
        "dividend",
        "deposit",
        "withdrawal"
    ]

    if transaction_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail="Invalid transaction type"
        )

    portfolio = db.query(Portfolio).filter(
        Portfolio.id == transaction.portfolio_id,
        Portfolio.user_id == current_user.id
    ).with_for_update().first()

    if not portfolio:
        raise HTTPException(
            status_code=404,
            detail="Portfolio not found"
        )

    holding = None
    stock = None

    # BUY AND SELL TRANSACTIONS
    if transaction_type in ["buy", "sell"]:

        if not transaction.stock_id:
            raise HTTPException(
                status_code=400,
                detail="Stock ID is required"
            )

        if transaction.quantity <= 0 or transaction.price <= 0:
            raise HTTPException(
                status_code=400,
                detail="Quantity and price must be greater than zero"
            )

        stock = db.query(Stock).filter(
            Stock.id == transaction.stock_id
        ).first()

        if not stock:
            raise HTTPException(
                status_code=404,
                detail="Stock not found"
            )

        total_amount = transaction.quantity * transaction.price

        holding = db.query(Holding).filter(
            Holding.portfolio_id == portfolio.id,
            Holding.stock_id == stock.id
        ).with_for_update().first()

        if transaction_type == "buy":

            total_cost = total_amount + transaction.commission

            if portfolio.cash_balance < total_cost:
                raise HTTPException(
                    status_code=400,
                    detail="Insufficient portfolio cash balance"
                )

            portfolio.cash_balance -= total_cost

            if holding:
                old_quantity = holding.quantity
                new_quantity = old_quantity + transaction.quantity

                old_cost = old_quantity * holding.average_cost

                holding.average_cost = (
                    old_cost + total_cost
                ) / new_quantity

                holding.quantity = new_quantity

            else:
                holding = Holding(
                    portfolio_id=portfolio.id,
                    stock_id=stock.id,
                    quantity=transaction.quantity,
                    average_cost=total_cost / transaction.quantity,
                    current_value=0,
                    profit_loss=0,
                    profit_loss_percentage=0
                )

                db.add(holding)
                db.flush()

        elif transaction_type == "sell":

            if not holding or holding.quantity < transaction.quantity:
                raise HTTPException(
                    status_code=400,
                    detail="Insufficient stock quantity to sell"
                )

            net_proceeds = total_amount - transaction.commission

            if net_proceeds < 0:
                raise HTTPException(
                    status_code=400,
                    detail="Commission cannot exceed sale amount"
                )

            portfolio.cash_balance += net_proceeds
            holding.quantity -= transaction.quantity

            if holding.quantity == 0:
                holding.average_cost = 0

    # DEPOSIT TRANSACTION
    elif transaction_type == "deposit":

        if transaction.total_amount <= 0:
            raise HTTPException(
                status_code=400,
                detail="Deposit amount must be greater than zero"
            )

        if transaction.commission > transaction.total_amount:
            raise HTTPException(
                status_code=400,
                detail="Commission cannot exceed deposit amount"
            )

        total_amount = transaction.total_amount

        portfolio.cash_balance += (
            total_amount - transaction.commission
        )

    # WITHDRAWAL TRANSACTION
    elif transaction_type == "withdrawal":

        if transaction.total_amount <= 0:
            raise HTTPException(
                status_code=400,
                detail="Withdrawal amount must be greater than zero"
            )

        total_amount = transaction.total_amount

        total_cost = total_amount + transaction.commission

        if portfolio.cash_balance < total_cost:
            raise HTTPException(
                status_code=400,
                detail="Insufficient cash balance for withdrawal"
            )

        portfolio.cash_balance -= total_cost

    # DIVIDEND TRANSACTION
    elif transaction_type == "dividend":

        if transaction.total_amount <= 0:
            raise HTTPException(
                status_code=400,
                detail="Dividend amount must be greater than zero"
            )

        if transaction.commission > transaction.total_amount:
            raise HTTPException(
                status_code=400,
                detail="Commission cannot exceed dividend amount"
            )

        total_amount = transaction.total_amount

        portfolio.cash_balance += (
            total_amount - transaction.commission
        )

        if transaction.stock_id:
            stock = db.query(Stock).filter(
                Stock.id == transaction.stock_id
            ).first()

            if not stock:
                raise HTTPException(
                    status_code=404,
                    detail="Stock not found"
                )

    # RECALCULATE PORTFOLIO VALUE
    update_portfolio_value(db, portfolio)

    # SAVE TRANSACTION
    new_transaction = Transaction(
        user_id=current_user.id,
        portfolio_id=portfolio.id,
        holding_id=holding.id if holding else None,
        stock_id=transaction.stock_id,
        transaction_type=transaction_type,
        quantity=transaction.quantity,
        price=transaction.price,
        total_amount=total_amount,
        commission=transaction.commission,
        notes=transaction.notes
    )

    db.add(new_transaction)

    try:
        db.commit()
        db.refresh(new_transaction)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to save transaction"
        )

    return new_transaction


@router.get("/", response_model=list[TransactionResponse])
def get_transactions(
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

    return db.query(Transaction).filter(
        Transaction.portfolio_id == portfolio_id,
        Transaction.user_id == current_user.id
    ).order_by(
        Transaction.transaction_date.desc()
    ).all()