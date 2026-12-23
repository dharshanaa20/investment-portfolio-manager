from fastapi import FastAPI
from app.routers import portfolios, stocks, holdings, transactions, analytics, alerts, auth
from apscheduler.schedulers.background import BackgroundScheduler
from app.services.scheduler import update_all_stock_prices
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
from fastapi.responses import HTMLResponse

app = FastAPI(
    title="Investment Portfolio Manager",
    description="Investment Portfolio Management System",
    version="1.0.0"
)
scheduler = BackgroundScheduler()
@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html"
    )
app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)

templates = Jinja2Templates(directory="app/templates")

@app.on_event("startup")
def start_scheduler():
    scheduler.add_job(
        update_all_stock_prices,
        "interval",
        hours=1,
        id="stock_price_updater",
        replace_existing=True
    )
    scheduler.start()


@app.on_event("shutdown")
def stop_scheduler():
    scheduler.shutdown()
app.include_router(portfolios.router)
app.include_router(stocks.router)
app.include_router(holdings.router)
app.include_router(transactions.router)
app.include_router(analytics.router)
app.include_router(alerts.router)
app.include_router(auth.router)

@app.get("/")
def home():
    return {
        "message": "Welcome to Investment Portfolio Manager!",
        "status": "Application is running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}