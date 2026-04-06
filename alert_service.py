from sqlalchemy.orm import Session
from models import FuelPrice, PriceHistory
from typing import List, Dict
import logging
from scraper import ScrapedPrice

logger = logging.getLogger(__name__)

class AlertService:
    def __init__(self, db: Session):
        self.db = db

    def update_prices(self, scraped_prices: List[ScrapedPrice]) -> List[Dict[str, str]]:
        """
        Update fuel prices in the database and detect changes.
        Returns a list of changes for alerting.
        """
        changes = []

        for price_data in scraped_prices:
            location = price_data.location
            station = price_data.station
            new_price = price_data.price

            # Find existing price
            existing = self.db.query(FuelPrice).filter(
                FuelPrice.location == location,
                FuelPrice.station == station
            ).first()

            if existing:
                if existing.price != new_price:
                    # Price changed
                    change_type = "increase" if new_price > existing.price else "decrease"
                    change_amount = abs(new_price - existing.price)

                    # Record in history
                    history = PriceHistory(
                        location=location,
                        station=station,
                        old_price=existing.price,
                        new_price=new_price
                    )
                    self.db.add(history)

                    # Update current price
                    existing.price = new_price
                    existing.last_updated

                    changes.append({
                        'location': location,
                        'station': station,
                        'new_price': new_price,
                        'change_amount': change_amount,
                        'change_type': change_type
                    })
            else:
                # New price entry
                fuel_price = FuelPrice(
                    location=location,
                    station=station,
                    price=new_price
                )
                self.db.add(fuel_price)

        self.db.commit()
        logger.info(f"Detected {len(changes)} price changes")
        return changes