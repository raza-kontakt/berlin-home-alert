#!/usr/bin/env python3
"""
Setup verification script to check if the system is properly configured.
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))


def check_python_version():
    """Check if Python version is adequate."""
    print("Checking Python version...", end=" ")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor}.{version.micro}")
        print("  Python 3.8 or higher is required!")
        return False


def check_dependencies():
    """Check if required dependencies are installed."""
    print("\nChecking dependencies:")
    
    required_packages = {
        'requests': 'HTTP requests',
        'bs4': 'BeautifulSoup4 (HTML parsing)',
        'schedule': 'Task scheduling',
    }
    
    optional_packages = {
        'plyer': 'Desktop notifications (plyer)',
        'notifypy': 'Desktop notifications (notifypy)',
    }
    
    all_ok = True
    
    # Check required
    for package, description in required_packages.items():
        try:
            __import__(package)
            print(f"  ✓ {description}")
        except ImportError:
            print(f"  ✗ {description} - NOT INSTALLED")
            all_ok = False
    
    # Check optional (at least one notification library)
    notification_ok = False
    for package, description in optional_packages.items():
        try:
            __import__(package)
            print(f"  ✓ {description}")
            notification_ok = True
        except ImportError:
            print(f"  ⚠ {description} - not installed (optional)")
    
    if not notification_ok:
        print("\n  ⚠ WARNING: No notification library found!")
        print("    Install at least one: pip install plyer OR pip install notify-py")
    
    return all_ok


def check_configuration():
    """Check if configuration is properly set up."""
    print("\nChecking configuration:")
    
    try:
        import config.preferences as config
        print("  ✓ Configuration file loaded")
        
        # Check key settings
        if config.DISTRICTS:
            print(f"  ✓ Districts configured: {len(config.DISTRICTS)} districts")
        else:
            print("  ⚠ No districts configured")
        
        if config.MAX_RENT_WARM > 0:
            print(f"  ✓ Rent limit: €{config.MAX_RENT_WARM}")
        else:
            print("  ⚠ Max rent not configured")
        
        print(f"  ✓ Check interval: {config.CHECK_INTERVAL_MINUTES} minutes")
        print(f"  ✓ Enabled scrapers: {', '.join(config.ENABLED_SCRAPERS)}")
        
        return True
        
    except Exception as e:
        print(f"  ✗ Error loading configuration: {e}")
        return False


def check_database():
    """Check if database can be initialized."""
    print("\nChecking database:")
    
    try:
        from database.db_manager import DatabaseManager
        import config.preferences as config
        
        db = DatabaseManager(config.DATABASE_PATH)
        print("  ✓ Database initialized successfully")
        
        stats = db.get_statistics()
        print(f"  ✓ Database contains {stats['total_apartments']} apartments")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"  ✗ Database error: {e}")
        return False


def check_notifications():
    """Check if notifications can be sent."""
    print("\nChecking notifications:")
    
    try:
        from alerts.notifier import DesktopNotifier
        import config.preferences as config
        
        notifier = DesktopNotifier(config)
        
        if notifier.notification_backend:
            print("  ✓ Notification backend available")
            
            response = input("  Do you want to send a test notification? (y/n): ")
            if response.lower() == 'y':
                if notifier.test_notification():
                    print("  ✓ Test notification sent successfully!")
                    return True
                else:
                    print("  ✗ Test notification failed")
                    return False
            else:
                print("  ⊘ Test notification skipped")
                return True
        else:
            print("  ✗ No notification backend available")
            return False
            
    except Exception as e:
        print(f"  ✗ Notification error: {e}")
        return False


def check_scrapers():
    """Check if scrapers can be initialized."""
    print("\nChecking scrapers:")
    
    try:
        import config.preferences as config
        from scrapers.immoscout_scraper import ImmoscoutScraper
        from scrapers.wg_gesucht_scraper import WgGesuchtScraper
        
        scraper_map = {
            'immoscout': ImmoscoutScraper,
            'wg_gesucht': WgGesuchtScraper,
        }
        
        all_ok = True
        for scraper_name in config.ENABLED_SCRAPERS:
            if scraper_name in scraper_map:
                try:
                    scraper_class = scraper_map[scraper_name]
                    scraper = scraper_class(config)
                    url = scraper.build_search_url()
                    print(f"  ✓ {scraper_name} scraper initialized")
                    print(f"    URL: {url[:80]}...")
                    scraper.close()
                except Exception as e:
                    print(f"  ✗ {scraper_name} scraper error: {e}")
                    all_ok = False
            else:
                print(f"  ✗ Unknown scraper: {scraper_name}")
                all_ok = False
        
        return all_ok
        
    except Exception as e:
        print(f"  ✗ Scraper error: {e}")
        return False


def print_summary(results):
    """Print summary of checks."""
    print("\n" + "="*70)
    print("SETUP CHECK SUMMARY")
    print("="*70)
    
    all_passed = all(results.values())
    
    for check, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {status}: {check}")
    
    print("="*70)
    
    if all_passed:
        print("\n✓ All checks passed! Your system is ready to use.")
        print("\nNext steps:")
        print("  1. Review config/preferences.py and adjust to your needs")
        print("  2. Run: python main.py --once (test single run)")
        print("  3. Run: python main.py (continuous monitoring)")
    else:
        print("\n✗ Some checks failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("  • Install dependencies: pip install -r requirements.txt")
        print("  • Check Python version: python3 --version")
        print("  • Review configuration: config/preferences.py")
    
    print()


def main():
    """Run all setup checks."""
    print("\n" + "#"*70)
    print("# Berlin Apartment Alert System - Setup Check")
    print("#"*70 + "\n")
    
    results = {
        'Python Version': check_python_version(),
        'Dependencies': check_dependencies(),
        'Configuration': check_configuration(),
        'Database': check_database(),
        'Scrapers': check_scrapers(),
        'Notifications': check_notifications(),
    }
    
    print_summary(results)


if __name__ == "__main__":
    main()

