# Testing Mode - Quick Setup

## The System is NOT Stuck!

When you run `python main.py`, it:
1. ✅ Runs first check immediately
2. ⏳ **Waits 30 minutes** for next check (this is normal!)
3. 🔁 Repeats every 30 minutes

## For Testing: Use Faster Checks

To test without waiting 30 minutes, temporarily change the check interval:

**Edit `config/preferences.py`:**

```python
# Change this line:
CHECK_INTERVAL_MINUTES = 30

# To this (checks every 2 minutes):
CHECK_INTERVAL_MINUTES = 2
```

⚠️ **Important:** Change it back to 30 when done testing!

## Better Testing Options

### Option 1: Single Run (Recommended for Testing)
```bash
python main.py --once
```
- Runs once and exits
- Perfect for testing scrapers
- No waiting needed

### Option 2: Test Notification Only
```bash
python main.py --test-notification
```
- Just tests if notifications work
- No scraping

### Option 3: View Database Stats
```bash
python main.py --stats
```
- Shows what's in the database
- No scraping

### Option 4: Continuous with Short Interval
```bash
# 1. Edit config/preferences.py
# 2. Set CHECK_INTERVAL_MINUTES = 2
# 3. Run:
python main.py
# 4. Press Ctrl+C to stop
# 5. Set CHECK_INTERVAL_MINUTES back to 30
```

## Understanding the Output

### Normal Behavior:
```
✓ First check complete. Next check in 30 minutes (at 15:47:42)
======================================================================
✓ System is running! Next check in 30 minutes.
  Press Ctrl+C to stop.
======================================================================

⏳ System running... Next check in 25.3 minutes    # Every 5 minutes
⏳ System running... Next check in 20.1 minutes
...
```

### How to Stop:
Press `Ctrl+C` in the terminal

## About the Scraping Errors You Saw

### ImmobilienScout24 - 401 Unauthorized
```
ERROR - Request failed: 401 Client Error: Unauthorized
```

**This is EXPECTED!** ImmobilienScout24 has anti-scraping protection:
- Requires authentication
- May need Selenium (browser automation)
- May need to use their official API
- This is a **demo implementation**

### WG-Gesucht - 0 Apartments Found
```
INFO - Found 0 apartments from wggesucht
```

**Possible reasons:**
- Website HTML structure changed (very common!)
- Need to update CSS selectors in `scrapers/wg_gesucht_scraper.py`
- Website may have different structure than expected
- May need to inspect actual HTML to update selectors

## How to Fix/Update Scrapers

Real-world scraping requires maintenance:

1. **Visit the website** in your browser
2. **Inspect the HTML** (Right-click → Inspect)
3. **Find the listing elements** and their class names
4. **Update the scraper** with correct selectors

Example:
```python
# In scrapers/wg_gesucht_scraper.py
# Update this line with actual class names from website:
listing_elements = soup.find_all('div', class_=re.compile(r'offer_list_item|wgg_card'))
```

## Production Recommendations

For real apartment hunting:

1. **Use official APIs** when available
2. **Consider Selenium** for JavaScript-heavy sites
3. **Respect robots.txt** and Terms of Service
4. **Add more robust error handling**
5. **Monitor and update scrapers** regularly

## Quick Test Workflow

```bash
# 1. Stop current run (Ctrl+C)

# 2. Quick test run
python main.py --once

# 3. Check what happened
cat app.log | tail -20

# 4. Check database
python main.py --stats

# 5. Test notifications
python main.py --test-notification

# 6. If ready for continuous monitoring
python main.py
```

## Remember

✅ The system IS working - it's just waiting between checks  
✅ Use `--once` for quick testing  
✅ Scrapers need real-world adjustment  
✅ Press Ctrl+C to stop anytime  

