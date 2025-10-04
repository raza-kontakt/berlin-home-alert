# Quick Start Guide

Get your Berlin apartment alert system up and running in 5 minutes!

## Step 1: Install Dependencies

```bash
# Navigate to project directory
cd belrin-home-alert

# Create virtual environment (recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

## Step 2: Configure Your Preferences

Edit `config/preferences.py` with your apartment criteria:

```python
# Essential settings to modify:

DISTRICTS = [
    "Friedrichshain",    # Your preferred districts
    "Kreuzberg",
    "Neukölln",
]

MAX_RENT_WARM = 1200     # Your maximum budget (€)
MIN_SIZE_SQM = 40        # Minimum apartment size
MIN_ROOMS = 2            # Minimum number of rooms
MAX_ROOMS = 3            # Maximum number of rooms
```

## Step 3: Test the System

Test notifications:
```bash
python main.py --test-notification
```

You should see a desktop notification appear!

## Step 4: Run a Test Search

Run a single search to test:
```bash
python main.py --once
```

Check the output in terminal and `app.log` file.

## Step 5: Start Continuous Monitoring

Start the continuous monitoring:
```bash
python main.py
```

The system will:
- ✅ Check for new apartments every 30 minutes
- ✅ Store matches in `apartments.db`
- ✅ Send notifications when new apartments are found
- ✅ Log all activity to `app.log`

Press `Ctrl+C` to stop.

## Tips

### Run in Background (macOS/Linux)

```bash
# Start in background
nohup python main.py > output.log 2>&1 &

# Check if running
ps aux | grep main.py

# Stop
pkill -f main.py
```

### Run on Startup (macOS)

Create a LaunchAgent plist file to run automatically on login.

### Run on Startup (Linux)

Add to crontab:
```bash
crontab -e
# Add line:
@reboot cd /path/to/belrin-home-alert && /path/to/venv/bin/python main.py
```

### Run on Startup (Windows)

Create a batch file and add to Windows Task Scheduler.

## Troubleshooting

### No Notifications?
- Run: `python main.py --test-notification`
- Check system notification settings
- Try: `pip install --upgrade plyer notify-py`

### No Apartments Found?
- Check your filters in `config/preferences.py` - they might be too strict
- Lower `MIN_MATCH_SCORE_FOR_NOTIFICATION` (default: 50)
- Check `app.log` for errors

### Scraping Errors?
- Websites may have changed their structure
- Check your internet connection
- Look at `app.log` for specific errors

## Next Steps

1. **Customize filters** in `config/preferences.py`
2. **Monitor the log** file: `tail -f app.log`
3. **View statistics**: `python main.py --stats`
4. **Export data**: Use database export functions

## Important Notes

⚠️ **Legal Considerations**:
- Respect website terms of service
- Use for personal apartment hunting only
- Don't overwhelm servers with requests

📧 **Want Email Alerts?**
- Configure SMTP in `alerts/email_notifier.py`
- Set `ENABLE_EMAIL_NOTIFICATIONS = True` in preferences

🤖 **Scrapers Note**:
- Scrapers are demonstration implementations
- Websites frequently change - you may need to update selectors
- Consider using official APIs when available

## Getting Help

1. Check `app.log` for detailed error messages
2. Read the full README.md
3. Verify all dependencies are installed
4. Ensure your Python version is 3.8+

Happy apartment hunting! 🏠

