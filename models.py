from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class FuelPrice(Base):
    __tablename__ = 'fuel_prices'

    id = Column(Integer, primary_key=True, index=True)
    location = Column(String, nullable=False)
    station = Column(String, nullable=True)
    price = Column(Float, nullable=False)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class PriceHistory(Base):
    __tablename__ = 'price_history'

    id = Column(Integer, primary_key=True, index=True)
    location = Column(String, nullable=False)
    station = Column(String, nullable=True)
    old_price = Column(Float, nullable=False)
    new_price = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)