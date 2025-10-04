"""
Desktop notification system for new apartment alerts.
"""

from typing import List
import platform

from database.models import Apartment
from utils.logger import get_logger
from utils.helpers import format_currency, truncate_text


class DesktopNotifier:
    """Handle desktop notifications for new apartments."""
    
    def __init__(self, config):
        """
        Initialize desktop notifier.
        
        Args:
            config: Configuration module with preferences
        """
        self.config = config
        self.logger = get_logger(self.__class__.__name__)
        self.notification_backend = self._initialize_backend()
    
    def _initialize_backend(self):
        """
        Initialize the appropriate notification backend for the platform.
        
        Returns:
            Notification backend object or None if unavailable
        """
        try:
            # Try plyer first (cross-platform)
            from plyer import notification
            self.logger.info("Using plyer for notifications")
            return notification
        except ImportError:
            try:
                # Fallback to notify-py
                from notifypy import Notify
                self.logger.info("Using notifypy for notifications")
                return Notify
            except ImportError:
                self.logger.warning(
                    "No notification library available. Install plyer or notifypy: "
                    "pip install plyer or pip install notify-py"
                )
                return None
    
    def send_notification(self, apartment: Apartment):
        """
        Send a desktop notification for a single apartment.
        
        Args:
            apartment: Apartment object to notify about
        """
        if not self.config.ENABLE_DESKTOP_NOTIFICATIONS:
            return
        
        if not self.notification_backend:
            self.logger.warning("Notification backend not available")
            return
        
        try:
            # Prepare notification content
            title = self._format_title(apartment)
            message = self._format_message(apartment)
            
            # Send notification based on backend type
            if hasattr(self.notification_backend, 'notify'):
                # plyer backend
                self.notification_backend.notify(
                    title=title,
                    message=message,
                    app_name="Berlin Apartment Alert",
                    timeout=10
                )
            else:
                # notifypy backend
                notification = self.notification_backend()
                notification.title = title
                notification.message = message
                notification.application_name = "Berlin Apartment Alert"
                notification.send()
            
            self.logger.info(f"Notification sent for: {apartment.title}")
            
        except Exception as e:
            self.logger.error(f"Failed to send notification: {e}", exc_info=True)
    
    def send_batch_notification(self, apartments: List[Apartment]):
        """
        Send a batch notification for multiple apartments.
        
        Args:
            apartments: List of Apartment objects
        """
        if not apartments:
            return
        
        if len(apartments) == 1:
            self.send_notification(apartments[0])
            return
        
        if not self.config.ENABLE_DESKTOP_NOTIFICATIONS:
            return
        
        if not self.notification_backend:
            return
        
        try:
            title = f"🏠 {len(apartments)} New Apartments Found!"
            
            # Create summary message
            message_parts = []
            for i, apt in enumerate(apartments[:5], 1):  # Show max 5
                district = apt.district or "Unknown"
                rent = format_currency(apt.rent_warm) if apt.rent_warm else "N/A"
                message_parts.append(f"{i}. {district} - {rent}")
            
            if len(apartments) > 5:
                message_parts.append(f"... and {len(apartments) - 5} more")
            
            message = "\n".join(message_parts)
            
            # Send notification
            if hasattr(self.notification_backend, 'notify'):
                self.notification_backend.notify(
                    title=title,
                    message=message,
                    app_name="Berlin Apartment Alert",
                    timeout=15
                )
            else:
                notification = self.notification_backend()
                notification.title = title
                notification.message = message
                notification.application_name = "Berlin Apartment Alert"
                notification.send()
            
            self.logger.info(f"Batch notification sent for {len(apartments)} apartments")
            
        except Exception as e:
            self.logger.error(f"Failed to send batch notification: {e}", exc_info=True)
    
    def _format_title(self, apartment: Apartment) -> str:
        """
        Format notification title.
        
        Args:
            apartment: Apartment object
            
        Returns:
            Formatted title string
        """
        district = apartment.district or "Berlin"
        rent = format_currency(apartment.rent_warm) if apartment.rent_warm else "Price TBA"
        
        return f"🏠 New Apartment in {district}! {rent}"
    
    def _format_message(self, apartment: Apartment) -> str:
        """
        Format notification message.
        
        Args:
            apartment: Apartment object
            
        Returns:
            Formatted message string
        """
        parts = []
        
        # Title
        if apartment.title:
            parts.append(truncate_text(apartment.title, 50))
        
        # Key details
        details = []
        
        if apartment.rent_warm:
            details.append(f"{format_currency(apartment.rent_warm)} warm")
        
        if apartment.size_sqm:
            details.append(f"{apartment.size_sqm}m²")
        
        if apartment.rooms:
            details.append(f"{apartment.rooms} rooms")
        
        if details:
            parts.append(" | ".join(details))
        
        # District/Address
        if apartment.district:
            parts.append(f"📍 {apartment.district}")
        
        # Match score
        if apartment.match_score:
            parts.append(f"⭐ Match: {apartment.match_score}%")
        
        # URL hint
        if apartment.url:
            parts.append("Click to view listing")
        
        return "\n".join(parts)
    
    def test_notification(self):
        """
        Send a test notification to verify the system works.
        """
        if not self.notification_backend:
            self.logger.error("Cannot send test notification - backend not available")
            return False
        
        try:
            title = "🏠 Berlin Apartment Alert - Test"
            message = "Notification system is working correctly!"
            
            if hasattr(self.notification_backend, 'notify'):
                self.notification_backend.notify(
                    title=title,
                    message=message,
                    app_name="Berlin Apartment Alert",
                    timeout=5
                )
            else:
                notification = self.notification_backend()
                notification.title = title
                notification.message = message
                notification.application_name = "Berlin Apartment Alert"
                notification.send()
            
            self.logger.info("Test notification sent successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Test notification failed: {e}", exc_info=True)
            return False

