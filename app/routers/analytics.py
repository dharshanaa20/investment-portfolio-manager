from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Portfolio
from app.routers.auth import get_current_user

from app.services.risk_service import calculate_portfolio_risk
from app.services.report_service import generate_portfolio_report
from app.services.optimization_service import optimize_portfolio
from app.services.analytics_service import calculate_portfolio_performance


router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"]
)


def verify_portfolio_access(
    portfolio_id: int,
    db: Session,
    current_user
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


@router.get("/portfolio/{portfolio_id}")
def get_portfolio_analytics(
    portfolio_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    verify_portfolio_access(portfolio_id, db, current_user)

    result = calculate_portfolio_performance(db, portfolio_id)

    if result is None:
        raise HTTPException(status_code=404, detail="Portfolio not found")

    return result


@router.get("/risk/{portfolio_id}")
def get_portfolio_risk(
    portfolio_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    verify_portfolio_access(portfolio_id, db, current_user)

    result = calculate_portfolio_risk(db, portfolio_id)

    if result is None:
        raise HTTPException(status_code=404, detail="Portfolio not found")

    return result


@router.get("/report/{portfolio_id}")
def get_portfolio_report(
    portfolio_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    verify_portfolio_access(portfolio_id, db, current_user)

    result = generate_portfolio_report(db, portfolio_id)

    if result is None:
        raise HTTPException(status_code=404, detail="Portfolio not found")

    return result


@router.get("/optimize/{portfolio_id}")
def get_portfolio_optimization(
    portfolio_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    verify_portfolio_access(portfolio_id, db, current_user)

    result = optimize_portfolio(db, portfolio_id)

    if result is None:
        raise HTTPException(status_code=404, detail="Portfolio not found")

    return result