# Berlin Apartment Alert System - Project Overview

## 📋 Project Summary

A comprehensive, production-ready Python system for monitoring Berlin apartment rental listings across multiple websites, with intelligent filtering, local database storage, and real-time notifications.

## 🏗️ Architecture

### Modular Design

The system follows a clean, modular architecture with clear separation of concerns:

```
├── config/              # Configuration and preferences
├── scrapers/            # Web scraping modules (extensible)
├── database/            # Data persistence layer
├── alerts/              # Notification systems
└── utils/               # Helper functions and logging
```

### Key Components

1. **Configuration Layer** (`config/`)
   - User preferences (districts, rent limits, size, features)
   - System settings (intervals, scrapers, notifications)
   - Fully customizable without code changes

2. **Scraping Layer** (`scrapers/`)
   - Abstract base class for extensibility
   - ImmobilienScout24 scraper (most popular in Berlin)
   - WG-Gesucht scraper (shared apartments & flats)
   - Easy to add new sources by extending base class
   - Rate limiting and error handling built-in

3. **Data Layer** (`database/`)
   - SQLite database for local storage
   - Structured data models with proper schemas
   - Deduplication logic
   - Query and export capabilities
   - Automatic cleanup of old listings

4. **Alert Layer** (`alerts/`)
   - Desktop notifications (cross-platform)
   - Email notifications (stub for future implementation)
   - Single and batch notification support
   - Customizable notification content

5. **Utility Layer** (`utils/`)
   - Comprehensive logging system
   - Data parsing and cleaning functions
   - German date/price format handling
   - Match scoring algorithm

## 🎯 Core Features

### Intelligent Filtering
- Multi-criteria filtering (location, price, size, rooms)
- Match score calculation (0-100%)
- Configurable threshold for notifications
- Support for required features (pets, balcony, etc.)

### Robust Data Management
- SQLite database with proper indexing
- Duplicate detection and prevention
- Historical data retention
- Export to JSON/CSV for analysis
- Statistics tracking

### Reliable Scraping
- Rate limiting to respect server load
- Automatic retries on failures
- User-agent rotation capability
- Error isolation (one scraper failure doesn't stop others)
- Comprehensive logging for debugging

### Flexible Notifications
- Desktop notifications (macOS, Linux, Windows)
- Clickable links to listings
- Single apartment or batch notifications
- Test notification command

## 📁 File Structure

```
belrin-home-alert/
│
├── config/
│   ├── __init__.py
│   └── preferences.py          # ⚙️ USER CONFIGURES THIS
│
├── scrapers/
│   ├── __init__.py
│   ├── base_scraper.py         # Abstract base class
│   ├── immoscout_scraper.py    # ImmobilienScout24
│   └── wg_gesucht_scraper.py   # WG-Gesucht
│
├── database/
│   ├── __init__.py
│   ├── models.py               # Data schemas
│   └── db_manager.py           # Database operations
│
├── alerts/
│   ├── __init__.py
│   ├── notifier.py             # Desktop notifications
│   └── email_notifier.py       # Email (stub)
│
├── utils/
│   ├── __init__.py
│   ├── logger.py               # Logging setup
│   └── helpers.py              # Utility functions
│
├── main.py                     # 🚀 MAIN ENTRY POINT
├── example_usage.py            # Example database queries
├── setup_check.py              # Verify installation
│
├── requirements.txt            # Python dependencies
├── README.md                   # Full documentation
├── QUICKSTART.md              # Quick start guide
├── PROJECT_OVERVIEW.md        # This file
├── .gitignore                 # Git ignore rules
│
└── apartments.db              # Database (auto-created)
```

## 🔄 Workflow

```
┌─────────────────────────────────────────────────────┐
│                   SCHEDULED CHECK                    │
│            (Every 30 minutes by default)             │
└──────────────────┬──────────────────────────────────┘
                   │
                   ▼
         ┌─────────────────┐
         │  For Each       │
         │  Enabled        │
         │  Scraper        │
         └────────┬────────┘
                  │
                  ▼
         ┌─────────────────┐
         │  Build Search   │
         │  URL with       │
         │  Preferences    │
         └────────┬────────┘
                  │
                  ▼
         ┌─────────────────┐
         │  Fetch HTML/    │
         │  JSON from      │
         │  Website        │
         └────────┬────────┘
                  │
                  ▼
         ┌─────────────────┐
         │  Parse Each     │
         │  Listing into   │
         │  Apartment Obj  │
         └────────┬────────┘
                  │
                  ▼
         ┌─────────────────┐
         │  Check if       │───Yes──→ Skip
         │  Already in DB? │
         └────────┬────────┘
                  │ No
                  ▼
         ┌─────────────────┐
         │  Calculate      │
         │  Match Score    │
         │  (0-100%)       │
         └────────┬────────┘
                  │
                  ▼
         ┌─────────────────┐
         │  Matches        │───No──→ Skip
         │  Criteria?      │
         └────────┬────────┘
                  │ Yes
                  ▼
         ┌─────────────────┐
         │  Store in       │
         │  Database       │
         └────────┬────────┘
                  │
                  ▼
         ┌─────────────────┐
         │  Send Desktop   │
         │  Notification   │
         └────────┬────────┘
                  │
                  ▼
         ┌─────────────────┐
         │  Log Activity   │
         └─────────────────┘
```

## 🛠️ Technical Stack

### Core Technologies
- **Python 3.8+**: Main programming language
- **SQLite**: Embedded database
- **BeautifulSoup4**: HTML parsing
- **Requests**: HTTP client

### Libraries
- `schedule`: Task scheduling
- `plyer` / `notify-py`: Cross-platform notifications
- `urllib3`: HTTP utilities
- `lxml`: Fast XML/HTML processing

### Optional Enhancements
- `selenium`: For JavaScript-heavy sites
- `python-dotenv`: Environment variable management
- Email SMTP libraries for email notifications

## 🎨 Design Patterns

### 1. Abstract Base Class Pattern
- `BaseScraper` defines interface for all scrapers
- Easy to add new sources without modifying existing code
- Enforces consistent behavior across scrapers

### 2. Repository Pattern
- `DatabaseManager` abstracts database operations
- Clean separation between data layer and business logic
- Easy to switch database backends if needed

### 3. Strategy Pattern
- Different notification strategies (desktop, email)
- Can add SMS, Telegram, etc. without changing core logic

### 4. Template Method Pattern
- `BaseScraper.scrape()` defines skeleton
- Subclasses implement specific steps
- Consistent error handling and logging

## 📊 Data Model

### Apartment Object

```python
@dataclass
class Apartment:
    # Identifiers
    listing_id: str          # Unique ID from source
    source: str              # Website name
    url: str                 # Link to listing
    
    # Location
    address: str
    district: str            # Berlin district
    postal_code: str
    
    # Financial
    rent_cold: float         # Kaltmiete
    rent_warm: float         # Warmmiete
    additional_costs: float  # Nebenkosten
    
    # Physical
    size_sqm: float          # Square meters
    rooms: float             # Number of rooms
    apartment_type: str      # Type description
    floor: int
    
    # Features (boolean)
    furnished: bool
    pets_allowed: bool
    balcony: bool
    terrace: bool
    garden: bool
    elevator: bool
    
    # Metadata
    available_from: str
    first_seen: str
    notified: bool
    match_score: int         # 0-100%
```

## 🚀 Usage Modes

### 1. Continuous Monitoring
```bash
python main.py
```
- Runs indefinitely
- Checks every 30 minutes (configurable)
- Best for active apartment hunting

### 2. Single Check
```bash
python main.py --once
```
- Runs one check and exits
- Good for testing or cron jobs

### 3. Test Notification
```bash
python main.py --test-notification
```
- Verifies notification system works
- No scraping performed

### 4. Statistics
```bash
python main.py --stats
```
- Shows database statistics
- No scraping performed

## 🔧 Customization Points

### Easy Customizations (No coding)
1. Change districts, price limits, size preferences
2. Enable/disable scrapers
3. Adjust check frequency
4. Modify notification settings

### Medium Customizations (Some coding)
1. Adjust match scoring algorithm
2. Add custom filters
3. Modify notification content
4. Add logging enhancements

### Advanced Customizations (More coding)
1. Add new scrapers for other websites
2. Implement email notifications
3. Add web dashboard
4. Integrate with external services (Telegram, Slack)
5. Add machine learning for better matching

## 📈 Scalability Considerations

### Current Implementation
- Single-threaded scraping (sequential)
- Local SQLite database
- Suitable for personal use

### Potential Enhancements
- **Parallel scraping**: Use threading/async for faster checks
- **Cloud database**: PostgreSQL/MySQL for multi-user
- **API backend**: REST API for mobile app integration
- **Caching layer**: Redis for frequently accessed data
- **Message queue**: RabbitMQ/Celery for background tasks

## ⚖️ Legal & Ethical Considerations

### Implemented Safeguards
1. **Rate Limiting**: Delays between requests
2. **Respectful User-Agent**: Identifies as automated tool
3. **Error Handling**: Graceful degradation on failures
4. **Personal Use Focus**: Not designed for commercial scraping

### User Responsibilities
1. Review and respect website Terms of Service
2. Check and honor robots.txt files
3. Don't overwhelm servers with requests
4. Use for personal apartment hunting only
5. Consider using official APIs when available

## 🐛 Debugging & Maintenance

### Log Files
- `app.log`: Main application log
- Rotation: 10MB max, keeps 3 backups
- Levels: DEBUG, INFO, WARNING, ERROR, CRITICAL

### Common Issues
1. **No apartments found**: Check filters, may be too strict
2. **Scraping errors**: Website structure changed
3. **Database locked**: Close other connections
4. **Notification not working**: Check permissions

### Monitoring
```bash
# Watch logs in real-time
tail -f app.log

# Check database
python main.py --stats

# Verify setup
python setup_check.py
```

## 📚 Documentation Files

1. **README.md**: Comprehensive guide with all details
2. **QUICKSTART.md**: Get started in 5 minutes
3. **PROJECT_OVERVIEW.md**: This file - architecture and design
4. **requirements.txt**: Python dependencies
5. **Code comments**: Inline documentation in all modules

## 🎯 Future Enhancements

### Planned Features
- [ ] Web dashboard for browsing apartments
- [ ] Map visualization of listings
- [ ] Price trend analysis
- [ ] Telegram/WhatsApp integration
- [ ] Machine learning for better matching
- [ ] Multi-city support
- [ ] Mobile app

### Community Contributions
- Additional scrapers for other websites
- Improved parsing accuracy
- Translation to other languages
- Performance optimizations
- Test coverage

## 📞 Support Resources

1. **Setup Verification**: Run `python setup_check.py`
2. **Example Code**: See `example_usage.py`
3. **Logs**: Check `app.log` for errors
4. **Documentation**: Read README.md and QUICKSTART.md

## 📄 License

Educational and personal use. Please respect website terms of service and local laws regarding web scraping.

---

**Version**: 1.0.0  
**Last Updated**: October 2025  
**Python Version**: 3.8+

