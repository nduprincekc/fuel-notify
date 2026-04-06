from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
import asyncio
import logging
from scraper import scrape_fuel_prices
from alert_service import AlertService
from telegram_service import TelegramService
from database import SessionLocal

logger = logging.getLogger(__name__)

class PriceScheduler:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.telegram_service = TelegramService()

    def scrape_and_alert(self):
        """
        Job to scrape prices, update database, and send alerts.
        """
        logger.info("Starting scheduled price check")

        db = SessionLocal()
        try:
            alert_service = AlertService(db)
            scraped_prices = scrape_fuel_prices()

            if scraped_prices:
                changes = alert_service.update_prices(scraped_prices)
                for change in changes:
                    self.telegram_service.send_alert(change)
            else:
                logger.warning("No prices scraped")

        except Exception as e:
            logger.error(f"Error in scheduled job: {e}")
        finally:
            db.close()

    def start(self):
        """
        Start the scheduler.
        """
        self.scheduler.add_job(
            self.scrape_and_alert,
            trigger=IntervalTrigger(minutes=30),
            id='price_check',
            name='Check fuel prices every 30 minutes'
        )
        self.scheduler.start()
        logger.info("Scheduler started")

    def stop(self):
        """
        Stop the scheduler.
        """
        self.scheduler.shutdown()
        logger.info("Scheduler stopped")