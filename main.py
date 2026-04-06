from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from models import FuelPrice, PriceHistory
from database import get_db, engine, Base
from scheduler import PriceScheduler
import logging
import uvicorn
from contextlib import asynccontextmanager

# Create tables
Base.metadata.create_all(bind=engine)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

scheduler = PriceScheduler()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    scheduler.start()
    yield
    # Shutdown
    scheduler.stop()

app = FastAPI(lifespan=lifespan)

@app.get("/prices")
def get_current_prices(db: Session = Depends(get_db)):
    """
    Get current fuel prices.
    """
    prices = db.query(FuelPrice).all()
    return prices

@app.get("/history")
def get_price_history(location: str = None, station: str = None, db: Session = Depends(get_db)):
    """
    Get price history, optionally filtered by location and station.
    """
    query = db.query(PriceHistory)
    if location:
        query = query.filter(PriceHistory.location == location)
    if station:
        query = query.filter(PriceHistory.station == station)
    history = query.all()
    return history

@app.post("/scrape")
def trigger_scrape(db: Session = Depends(get_db)):
    """
    Manually trigger a price scrape.
    """
    try:
        from scraper import scrape_fuel_prices
        from alert_service import AlertService
        from telegram_service import TelegramService

        alert_service = AlertService(db)
        telegram_service = TelegramService()

        scraped_prices = scrape_fuel_prices()
        changes = alert_service.update_prices(scraped_prices)
        for change in changes:
            telegram_service.send_alert(change)

        return {"message": f"Scraped {len(scraped_prices)} prices, {len(changes)} changes detected"}

    except Exception as e:
        logger.error(f"Manual scrape failed: {e}")
        raise HTTPException(status_code=500, detail="Scrape failed")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)