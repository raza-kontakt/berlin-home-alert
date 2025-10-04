# Berlin Apartment Rental Alert System 🏠

A Python-based automated system that monitors rental listings in Berlin, stores them in a local database, and sends instant notifications when new apartments matching your preferences become available.

## Features

- 🔍 **Multi-source scraping**: Monitor multiple rental websites (ImmobilienScout24, WG-Gesucht, etc.)
- 💾 **Local SQLite database**: Store all listings for historical tracking
- 🔔 **Instant notifications**: Desktop notifications when new apartments match your criteria
- ⚙️ **Highly configurable**: Customize search preferences, districts, rent limits, and more
- 📊 **Smart filtering**: Automatic match scoring based on your preferences
- 🔄 **Continuous monitoring**: Scheduled checks every 30 minutes (configurable)
- 📈 **Statistics tracking**: Monitor how many apartments you've found over time

## Project Structure

```
belrin-home-alert/
├── config/
│   └── preferences.py          # User preferences configuration
├── scrapers/
│   ├── base_scraper.py         # Abstract base class
│   ├── immoscout_scraper.py    # ImmobilienScout24 scraper
│   └── wg_gesucht_scraper.py   # WG-Gesucht scraper
├── database/
│   ├── db_manager.py           # Database operations
│   └── models.py               # Data models
├── alerts/
│   ├── notifier.py             # Desktop notifications
│   └── email_notifier.py       # Email alerts (stub)
├── utils/
│   ├── logger.py               # Logging configuration
│   └── helpers.py              # Utility functions
├── main.py                     # Main entry point
├── requirements.txt            # Dependencies
├── apartments.db               # SQLite database (auto-created)
└── README.md                   # This file
```

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup Steps

1. **Clone or download the project**:
   ```bash
   cd belrin-home-alert
   ```

2. **Create a virtual environment** (recommended):
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure your preferences**:
   Edit `config/preferences.py` to set your apartment criteria:
   ```python
   DISTRICTS = ["Friedrichshain", "Kreuzberg", "Neukölln"]
   MAX_RENT_WARM = 1200
   MIN_SIZE_SQM = 40
   MIN_ROOMS = 2
   # ... and more
   ```

## Usage

### Continuous Monitoring (Recommended)

Run the system continuously with automatic checks every 30 minutes:

```bash
python main.py
```

The system will:
- Check all configured websites every 30 minutes
- Store new apartments in the database
- Send desktop notifications for matches
- Log all activities to `app.log`

To stop, press `Ctrl+C`.

### Single Check

Run a single check and exit:

```bash
python main.py --once
```

### Test Notifications

Verify your notification system works:

```bash
python main.py --test-notification
```

### View Statistics

See database statistics:

```bash
python main.py --stats
```

## Configuration Guide

### Core Settings (`config/preferences.py`)

#### Location
```python
DISTRICTS = [
    "Friedrichshain",
    "Kreuzberg",
    "Neukölln",
    # Add your preferred districts
]
```

#### Rent
```python
MAX_RENT_WARM = 1200  # Maximum warm rent in EUR
MIN_RENT_WARM = 0
MAX_RENT_COLD = 1000
```

#### Size & Rooms
```python
MIN_SIZE_SQM = 40
MAX_SIZE_SQM = 80
MIN_ROOMS = 1
MAX_ROOMS = 3
```

#### Features
```python
REQUIRE_PETS_ALLOWED = True   # Only show pet-friendly apartments
REQUIRE_FURNISHED = None      # None = don't care
REQUIRE_BALCONY = False
```

#### Monitoring
```python
CHECK_INTERVAL_MINUTES = 30   # How often to check
ENABLED_SCRAPERS = [
    "immoscout",
    "wg_gesucht",
]
```

## How It Works

1. **Scraping**: The system fetches listings from configured websites based on your preferences
2. **Parsing**: Extracts relevant information (rent, size, location, etc.)
3. **Deduplication**: Checks if the apartment is already in the database
4. **Filtering**: Applies your preference filters and calculates a match score
5. **Storage**: Saves qualifying apartments to SQLite database
6. **Notification**: Sends desktop notification for new matches
7. **Logging**: Records all activities for debugging and tracking

## Database Management

### Export Data

The database manager supports exporting data:

```python
from database.db_manager import DatabaseManager

db = DatabaseManager()

# Export to JSON
db.export_to_json("apartments.json")

# Export to CSV
db.export_to_csv("apartments.csv")
```

### Query Apartments

```python
# Get all apartments
apartments = db.get_all_apartments(limit=10)

# Query with filters
apartments = db.query_apartments({
    'district': 'Kreuzberg',
    'rent_warm': ('<=', 1000)
})

# Get statistics
stats = db.get_statistics()
print(stats)
```

## Important Notes

### Web Scraping Considerations

⚠️ **Legal and Ethical Notice**:

1. **Website Terms of Service**: Always respect the terms of service of websites you scrape
2. **Rate Limiting**: The system implements delays between requests to avoid overloading servers
3. **robots.txt**: Consider checking and respecting robots.txt files
4. **Official APIs**: When available, prefer official APIs over scraping
5. **Personal Use**: This tool is intended for personal, non-commercial use

### Scraper Maintenance

Websites frequently change their HTML structure. Scrapers may need updates:

- Check logs for parsing errors
- Update CSS selectors in scraper files
- Consider using Selenium for JavaScript-heavy sites

### Notification Setup

**macOS**: Notifications should work out of the box

**Linux**: May require additional setup:
```bash
sudo apt-get install libnotify-bin
```

**Windows**: Install Windows Toast notification library:
```bash
pip install win10toast
```

## Troubleshooting

### No Notifications Appearing

1. Check if notification library is installed:
   ```bash
   pip install plyer notify-py
   ```
2. Test notifications:
   ```bash
   python main.py --test-notification
   ```
3. Check system notification settings

### Scraping Errors

1. Check `app.log` for detailed error messages
2. Verify internet connection
3. Website may have changed structure (update selectors)
4. You might be rate-limited (increase `REQUEST_DELAY_SECONDS`)

### Database Issues

1. Delete `apartments.db` to start fresh
2. Check file permissions
3. Ensure sufficient disk space

## Customization

### Add a New Scraper

1. Create a new file in `scrapers/` (e.g., `immowelt_scraper.py`)
2. Inherit from `BaseScraper`
3. Implement required methods:
   - `build_search_url()`
   - `fetch_listings()`
   - `parse_listing()`
   - `extract_listing_id()`
4. Add to `config/preferences.py` ENABLED_SCRAPERS

### Add Email Notifications

1. Configure SMTP settings in `alerts/email_notifier.py`
2. Implement `_send_email()` method
3. Enable in `config/preferences.py`:
   ```python
   ENABLE_EMAIL_NOTIFICATIONS = True
   EMAIL_RECIPIENT = "your.email@example.com"
   ```

## Performance Tips

- Reduce `CHECK_INTERVAL_MINUTES` for more frequent checks (but respect rate limits)
- Enable `LISTING_RETENTION_DAYS` to automatically clean old entries
- Use `MAX_RESULTS_PER_CHECK` to limit processing time
- Run in background on a server for 24/7 monitoring

## Future Enhancements

Potential improvements for this system:

- [ ] Web dashboard for browsing apartments
- [ ] Machine learning for better match scoring
- [ ] Price trend analysis and alerts
- [ ] Integration with Telegram/WhatsApp
- [ ] Map visualization of apartments
- [ ] Automatic application submission
- [ ] Multi-city support

## Contributing

Feel free to enhance this system:

1. Add more scrapers for different websites
2. Improve parsing accuracy
3. Add new features
4. Fix bugs
5. Update documentation

## License

This project is for educational and personal use. Respect website terms of service and local laws regarding web scraping.

## Support

For issues or questions:
1. Check the logs in `app.log`
2. Review this README
3. Update scraper selectors if websites changed
4. Ensure all dependencies are installed

## Disclaimer

This tool is provided as-is for educational purposes. Users are responsible for:
- Complying with website terms of service
- Respecting robots.txt files
- Following local laws regarding web scraping
- Using the tool ethically and responsibly

Happy apartment hunting in Berlin! 🏠🎉

