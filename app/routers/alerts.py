from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.models import Stock, PriceAlert
from app.database import get_db
from app.schemas import PriceAlertCreate, PriceAlertResponse
from app.services.alert_service import check_price_alerts
from app.routers.auth import get_current_user


router = APIRouter(
    prefix="/alerts",
    tags=["Price Alerts"]
)


# 1. Existing market price-change alerts
@router.get("/check")
def get_price_alerts(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    alerts = check_price_alerts(db)

    return {
        "total_alerts": len(alerts),
        "alerts": alerts
    }


# 2. Existing alert for a particular stock
@router.get("/stock/{symbol}")
def get_stock_alert(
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
            detail="Stock not found"
        )

    if not stock.previous_close or stock.previous_close <= 0:
        return {
            "symbol": stock.symbol,
            "message": "Previous closing price unavailable"
        }

    change = (
        (stock.current_price - stock.previous_close)
        / stock.previous_close
    ) * 100

    return {
        "symbol": stock.symbol,
        "current_price": stock.current_price,
        "previous_close": stock.previous_close,
        "percentage_change": round(change, 2),
        "alert_triggered": abs(change) >= 5
    }


# 3. Create a configurable price alert
@router.post("/", response_model=PriceAlertResponse)
def create_price_alert(
    alert: PriceAlertCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    condition = alert.condition.lower().strip()

    if condition not in ["above", "below"]:
        raise HTTPException(
            status_code=400,
            detail="Condition must be either 'above' or 'below'"
        )

    stock = db.query(Stock).filter(
        Stock.id == alert.stock_id
    ).first()

    if not stock:
        raise HTTPException(
            status_code=404,
            detail="Stock not found"
        )

    new_alert = PriceAlert(
        user_id=current_user.id,
        stock_id=alert.stock_id,
        target_price=alert.target_price,
        condition=condition,
        is_active=True
    )

    db.add(new_alert)
    db.commit()
    db.refresh(new_alert)

    return new_alert


# 4. Get the current user's configurable alerts
@router.get("/", response_model=list[PriceAlertResponse])
def get_my_price_alerts(
    active_only: bool = False,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    query = db.query(PriceAlert).filter(
        PriceAlert.user_id == current_user.id
    )

    if active_only:
        query = query.filter(
            PriceAlert.is_active == True
        )

    return query.order_by(
        PriceAlert.created_at.desc()
    ).all()


# 5. Check whether the current user's target alerts have triggered
@router.post("/check-targets")
def check_target_price_alerts(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    alerts = db.query(PriceAlert).filter(
        PriceAlert.user_id == current_user.id,
        PriceAlert.is_active == True
    ).all()

    triggered_alerts = []

    for alert in alerts:
        stock = db.query(Stock).filter(
            Stock.id == alert.stock_id
        ).first()

        if not stock:
            continue

        triggered = (
            alert.condition == "above"
            and stock.current_price >= alert.target_price
        ) or (
            alert.condition == "below"
            and stock.current_price <= alert.target_price
        )

        if triggered:
            alert.is_active = False
            alert.triggered_at = datetime.utcnow()

            triggered_alerts.append({
                "alert_id": alert.id,
                "symbol": stock.symbol,
                "current_price": stock.current_price,
                "target_price": alert.target_price,
                "condition": alert.condition,
                "message": (
                    f"{stock.symbol} has reached your target price condition."
                )
            })

    db.commit()

    return {
        "total_triggered": len(triggered_alerts),
        "triggered_alerts": triggered_alerts
    }