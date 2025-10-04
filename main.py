#!/usr/bin/env python3
"""
Berlin Apartment Rental Alert System
Main entry point and orchestration script.
"""

import sys
import time
import signal
from datetime import datetime
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

import schedule

# Import modules
import config.preferences as config
from database.db_manager import DatabaseManager
from database.models import Apartment
from scrapers.immoscout_scraper import ImmoscoutScraper
from scrapers.wg_gesucht_scraper import WgGesuchtScraper
from alerts.notifier import DesktopNotifier
from alerts.email_notifier import EmailNotifier
from utils.logger import setup_logger, get_logger
from utils.helpers import calculate_match_score


class ApartmentAlertSystem:
    """Main application class for apartment monitoring."""
    
    def __init__(self):
        """Initialize the apartment alert system."""
        # Setup logging
        self.logger = setup_logger(
            name="apartment_alert",
            log_file=config.LOG_FILE,
            log_level=config.LOG_LEVEL,
            max_size_mb=config.LOG_MAX_SIZE_MB,
            backup_count=config.LOG_BACKUP_COUNT
        )
        
        self.logger.info("=" * 70)
        self.logger.info("Berlin Apartment Alert System Starting")
        self.logger.info("=" * 70)
        
        # Initialize components
        self.db_manager = DatabaseManager(config.DATABASE_PATH)
        self.desktop_notifier = DesktopNotifier(config)
        self.email_notifier = EmailNotifier(config)
        
        # Initialize scrapers
        self.scrapers = self._initialize_scrapers()
        
        # Track running state
        self.running = True
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _initialize_scrapers(self):
        """
        Initialize enabled scrapers based on configuration.
        
        Returns:
            Dictionary of scraper instances
        """
        scrapers = {}
        
        scraper_map = {
            'immoscout': ImmoscoutScraper,
            'wg_gesucht': WgGesuchtScraper,
        }
        
        for scraper_name in config.ENABLED_SCRAPERS:
            if scraper_name in scraper_map:
                try:
                    scraper_class = scraper_map[scraper_name]
                    scrapers[scraper_name] = scraper_class(config)
                    self.logger.info(f"Initialized scraper: {scraper_name}")
                except Exception as e:
                    self.logger.error(f"Failed to initialize {scraper_name} scraper: {e}")
            else:
                self.logger.warning(f"Unknown scraper: {scraper_name}")
        
        return scrapers
    
    def _signal_handler(self, signum, frame):
        """
        Handle shutdown signals gracefully.
        
        Args:
            signum: Signal number
            frame: Current stack frame
        """
        self.logger.info("Shutdown signal received, cleaning up...")
        self.running = False
    
    def check_apartments(self):
        """Main job that checks for new apartments."""
        self.logger.info(f"Starting apartment check at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        new_apartments = []
        total_found = 0
        
        # Scrape each enabled source
        for scraper_name, scraper in self.scrapers.items():
            try:
                self.logger.info(f"Checking {scraper_name}...")
                apartments = scraper.scrape()
                total_found += len(apartments)
                
                # Process each apartment
                for apartment in apartments:
                    if self._process_apartment(apartment):
                        new_apartments.append(apartment)
                
                self.logger.info(
                    f"Processed {len(apartments)} apartments from {scraper_name}, "
                    f"{len(new_apartments)} new"
                )
                
            except Exception as e:
                self.logger.error(f"Error scraping {scraper_name}: {e}", exc_info=True)
                continue
        
        # Send notifications for new apartments
        if new_apartments:
            self._send_notifications(new_apartments)
        
        # Log summary
        self._log_summary(total_found, new_apartments)
        
        # Cleanup old listings if configured
        if config.LISTING_RETENTION_DAYS > 0:
            deleted = self.db_manager.cleanup_old_listings(config.LISTING_RETENTION_DAYS)
            if deleted:
                self.logger.info(f"Cleaned up {deleted} old listings")
    
    def _process_apartment(self, apartment: Apartment) -> bool:
        """
        Process a single apartment: check duplicates, filter, calculate score, store.
        
        Args:
            apartment: Apartment object to process
            
        Returns:
            True if apartment is new and matches criteria, False otherwise
        """
        # Check if already exists
        if self.db_manager.apartment_exists(apartment.listing_id, apartment.source):
            return False
        
        # Calculate match score
        apartment.match_score = calculate_match_score(apartment, config)
        
        # Apply filters
        if not self._matches_criteria(apartment):
            self.logger.debug(
                f"Apartment does not match criteria: {apartment.title} "
                f"(score: {apartment.match_score})"
            )
            return False
        
        # Store in database
        try:
            apartment_id = self.db_manager.insert_apartment(apartment)
            self.logger.info(
                f"New apartment stored (ID: {apartment_id}): {apartment.title} "
                f"[{apartment.district}, €{apartment.rent_warm}, {apartment.match_score}%]"
            )
            return True
        except Exception as e:
            self.logger.error(f"Failed to store apartment: {e}", exc_info=True)
            return False
    
    def _matches_criteria(self, apartment: Apartment) -> bool:
        """
        Check if apartment matches user criteria.
        
        Args:
            apartment: Apartment object
            
        Returns:
            True if matches, False otherwise
        """
        # Must have minimum match score
        if apartment.match_score < config.MIN_MATCH_SCORE_FOR_NOTIFICATION:
            return False
        
        # District filter
        if config.DISTRICTS and apartment.district:
            from utils.helpers import normalize_district
            normalized = normalize_district(apartment.district)
            if not any(normalize_district(d) == normalized for d in config.DISTRICTS):
                return False
        
        # Rent filter
        if apartment.rent_warm:
            if apartment.rent_warm > config.MAX_RENT_WARM:
                return False
            if apartment.rent_warm < config.MIN_RENT_WARM:
                return False
        
        # Size filter
        if apartment.size_sqm:
            if apartment.size_sqm < config.MIN_SIZE_SQM or apartment.size_sqm > config.MAX_SIZE_SQM:
                return False
        
        # Rooms filter
        if apartment.rooms:
            if apartment.rooms < config.MIN_ROOMS or apartment.rooms > config.MAX_ROOMS:
                return False
        
        # Required features
        if config.REQUIRE_FURNISHED is not None:
            if apartment.furnished != config.REQUIRE_FURNISHED:
                return False
        
        if config.REQUIRE_PETS_ALLOWED is not None:
            if apartment.pets_allowed != config.REQUIRE_PETS_ALLOWED:
                return False
        
        return True
    
    def _send_notifications(self, apartments: list):
        """
        Send notifications for new apartments.
        
        Args:
            apartments: List of Apartment objects
        """
        try:
            # Desktop notifications
            if config.ENABLE_DESKTOP_NOTIFICATIONS:
                if len(apartments) == 1:
                    self.desktop_notifier.send_notification(apartments[0])
                else:
                    self.desktop_notifier.send_batch_notification(apartments)
            
            # Email notifications
            if config.ENABLE_EMAIL_NOTIFICATIONS:
                if len(apartments) == 1:
                    self.email_notifier.send_notification(apartments[0])
                else:
                    self.email_notifier.send_batch_notification(apartments)
            
            # Mark as notified
            for apartment in apartments:
                self.db_manager.mark_as_notified(apartment.listing_id, apartment.source)
        
        except Exception as e:
            self.logger.error(f"Error sending notifications: {e}", exc_info=True)
    
    def _log_summary(self, total_found: int, new_apartments: list):
        """
        Log summary of the check.
        
        Args:
            total_found: Total apartments found
            new_apartments: List of new apartments
        """
        stats = self.db_manager.get_statistics()
        
        self.logger.info("-" * 70)
        self.logger.info(f"Check completed at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.logger.info(f"Total apartments found: {total_found}")
        self.logger.info(f"New apartments: {len(new_apartments)}")
        self.logger.info(f"Total in database: {stats['total_apartments']}")
        self.logger.info(f"New today: {stats['new_today']}")
        self.logger.info("-" * 70)
    
    def run_once(self):
        """Run a single check cycle."""
        self.logger.info("Running single check...")
        self.check_apartments()
    
    def run_continuous(self):
        """Run continuously with scheduled checks."""
        self.logger.info(
            f"Starting continuous monitoring (checking every {config.CHECK_INTERVAL_MINUTES} minutes)"
        )
        
        # Schedule the job
        schedule.every(config.CHECK_INTERVAL_MINUTES).minutes.do(self.check_apartments)
        
        # Run first check immediately
        self.check_apartments()
        
        # Show next check time
        next_check = datetime.now().timestamp() + (config.CHECK_INTERVAL_MINUTES * 60)
        self.logger.info(
            f"✓ First check complete. Next check in {config.CHECK_INTERVAL_MINUTES} minutes "
            f"(at {datetime.fromtimestamp(next_check).strftime('%H:%M:%S')})"
        )
        print(f"\n{'='*70}")
        print(f"✓ System is running! Next check in {config.CHECK_INTERVAL_MINUTES} minutes.")
        print(f"  Press Ctrl+C to stop.")
        print(f"{'='*70}\n")
        
        # Keep running with periodic status updates
        last_status_time = time.time()
        status_interval = 300  # Show status every 5 minutes
        
        while self.running:
            schedule.run_pending()
            
            # Show periodic status message
            current_time = time.time()
            if current_time - last_status_time >= status_interval:
                next_run = schedule.next_run()
                if next_run:
                    minutes_until = (next_run - datetime.now()).total_seconds() / 60
                    self.logger.info(f"⏳ System running... Next check in {minutes_until:.1f} minutes")
                last_status_time = current_time
            
            time.sleep(1)
        
        self.cleanup()
    
    def cleanup(self):
        """Cleanup resources before shutdown."""
        self.logger.info("Cleaning up resources...")
        
        # Close scraper sessions
        for scraper in self.scrapers.values():
            try:
                scraper.close()
            except:
                pass
        
        # Close database
        try:
            self.db_manager.close()
        except:
            pass
        
        self.logger.info("Shutdown complete")


def main():
    """Main entry point."""
    # Check command line arguments
    import argparse
    
    parser = argparse.ArgumentParser(description="Berlin Apartment Alert System")
    parser.add_argument(
        '--once',
        action='store_true',
        help='Run once and exit (instead of continuous monitoring)'
    )
    parser.add_argument(
        '--test-notification',
        action='store_true',
        help='Send a test notification and exit'
    )
    parser.add_argument(
        '--stats',
        action='store_true',
        help='Show database statistics and exit'
    )
    
    args = parser.parse_args()
    
    # Create system instance
    system = ApartmentAlertSystem()
    
    # Handle different modes
    if args.test_notification:
        print("Sending test notification...")
        system.desktop_notifier.test_notification()
        return
    
    if args.stats:
        print("\nDatabase Statistics:")
        print("=" * 50)
        stats = system.db_manager.get_statistics()
        for key, value in stats.items():
            print(f"{key}: {value}")
        return
    
    if args.once:
        system.run_once()
    else:
        system.run_continuous()


if __name__ == "__main__":
    main()

