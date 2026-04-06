# Fuel Price Alert System

A production-ready system that scrapes fuel prices from https://fuely.ng/prices, stores them in PostgreSQL, tracks changes, and sends Telegram alerts.

## Features

- Web scraping with BeautifulSoup
- PostgreSQL database with SQLAlchemy ORM
- Background job scheduling with APScheduler
- Telegram bot integration for alerts
- FastAPI REST API
- Comprehensive logging and error handling

## Setup

### Prerequisites

- Python 3.8+
- PostgreSQL database
- Telegram Bot Token (get from @BotFather)
- Telegram Chat ID

### Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd fuel-notify
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Set up environment variables:
   - Copy `.env.example` to `.env`
   - Fill in your values:
     ```
     TELEGRAM_BOT_TOKEN=your_bot_token
     TELEGRAM_CHAT_ID=your_chat_id
     DATABASE_URL=postgresql://username:password@localhost:5432/fuel_notify
     ```

5. Create the database:
   ```bash
   createdb fuel_notify
   ```

6. Run database migrations (if using Alembic):
   ```bash
   alembic upgrade head
   ```
   Or the tables will be created automatically on first run.

### Running Locally

1. Start the application:
   ```bash
   python main.py
   ```

2. The API will be available at http://localhost:8000

3. The scheduler will automatically start and check prices every 30 minutes.

### API Endpoints

- `GET /prices` - Get current fuel prices
- `GET /history` - Get price change history (optional query params: location, station)
- `POST /scrape` - Manually trigger a price scrape

### Telegram Setup

1. Create a bot with @BotFather on Telegram
2. Get your bot token
3. Send a message to your bot
4. Get your chat ID by calling the Telegram API or using a bot like @userinfobot

## Architecture

- `scraper.py` - Handles web scraping
- `models.py` - SQLAlchemy models
- `database.py` - Database connection
- `alert_service.py` - Detects price changes
- `telegram_service.py` - Sends Telegram alerts
- `scheduler.py` - Manages background jobs
- `main.py` - FastAPI application

## Deployment

For production deployment:

1. Use a production WSGI server like Gunicorn
2. Set up PostgreSQL properly
3. Use environment variables securely
4. Consider using Docker for containerization
5. Set up monitoring and logging

## Improvements

- **Async Scraping**: Use aiohttp for asynchronous HTTP requests to improve performance
- **Caching**: Implement Redis caching for scraped data to reduce database load
- **Scaling**: Use Celery for distributed task processing
- **Rate Limiting**: Add rate limiting to scraping to avoid being blocked
- **Error Handling**: Implement retry mechanisms with exponential backoff
- **Monitoring**: Add metrics collection with Prometheus
- **Testing**: Add comprehensive unit and integration tests