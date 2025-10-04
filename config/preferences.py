"""
Configuration file for apartment search preferences.
Modify these settings to match your apartment hunting criteria.
"""

# ============================================================================
# LOCATION PREFERENCES
# ============================================================================

DISTRICTS = [
    "Friedrichshain",
    "Kreuzberg",
    "Neukölln",
    "Prenzlauer Berg",
    "Mitte",
    "Charlottenburg",
    "Schöneberg"
]

# Optional: Specific postal codes (leave empty to use districts only)
POSTAL_CODES = [
    # "10245",  # Friedrichshain
    # "10997",  # Kreuzberg
    # "10115",  # Mitte
]

# ============================================================================
# APARTMENT SPECIFICATIONS
# ============================================================================

# Apartment type preferences (empty list means all types)
APARTMENT_TYPES = [
    # "WG-Zimmer",
    "1-Zimmer-Wohnung",
    "2-Zimmer-Wohnung",
    # "3-Zimmer-Wohnung",
]

# Room count
MIN_ROOMS = 1
MAX_ROOMS = 3

# Size preferences (square meters)
MIN_SIZE_SQM = 40
MAX_SIZE_SQM = 80

# ============================================================================
# RENT PREFERENCES (in EUR)
# ============================================================================

# Cold rent (Kaltmiete)
MIN_RENT_COLD = 0
MAX_RENT_COLD = 1000

# Warm rent (Warmmiete) - most important filter
MIN_RENT_WARM = 0
MAX_RENT_WARM = 1200

# Maximum additional costs (Nebenkosten)
MAX_ADDITIONAL_COSTS = 300

# ============================================================================
# ADDITIONAL FEATURES
# ============================================================================

# Set to True to require these features, False or None to ignore
REQUIRE_FURNISHED = None  # True, False, or None
REQUIRE_PETS_ALLOWED = None
REQUIRE_BALCONY = None
REQUIRE_TERRACE = None
REQUIRE_GARDEN = None
REQUIRE_ELEVATOR = None

# Maximum floor number (None for no limit)
MAX_FLOOR = None

# Availability date range
# Format: "YYYY-MM-DD" or None for any date
AVAILABLE_FROM_MIN = None  # e.g., "2025-10-01"
AVAILABLE_FROM_MAX = None  # e.g., "2025-12-31"

# ============================================================================
# SEARCH CONFIGURATION
# ============================================================================

# How often to check for new apartments (in minutes)
CHECK_INTERVAL_MINUTES = 30

# Which websites to monitor
ENABLED_SCRAPERS = [
    "immoscout",
    "wg_gesucht",
    # "immowelt",  # Can be enabled in future
]

# Maximum results to fetch per check per website
MAX_RESULTS_PER_CHECK = 50

# ============================================================================
# NOTIFICATION SETTINGS
# ============================================================================

# Enable desktop notifications
ENABLE_DESKTOP_NOTIFICATIONS = True

# Play sound with notification
NOTIFICATION_SOUND = True

# Email notifications (requires configuration in email_notifier.py)
ENABLE_EMAIL_NOTIFICATIONS = False
EMAIL_RECIPIENT = "your.email@example.com"

# Minimum match score to trigger notification (0-100)
# Lower values = more notifications, higher values = only best matches
MIN_MATCH_SCORE_FOR_NOTIFICATION = 50

# ============================================================================
# SCRAPER SETTINGS
# ============================================================================

# Delay between requests to same website (seconds)
REQUEST_DELAY_SECONDS = 2

# Maximum retries for failed requests
MAX_RETRIES = 3

# Request timeout (seconds)
REQUEST_TIMEOUT = 10

# User agent for requests
USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"

# ============================================================================
# DATABASE SETTINGS
# ============================================================================

# Database file location (relative to project root)
DATABASE_PATH = "apartments.db"

# Keep listings for how many days (0 = keep forever)
LISTING_RETENTION_DAYS = 90

# ============================================================================
# LOGGING SETTINGS
# ============================================================================

# Log file location
LOG_FILE = "app.log"

# Log level: DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_LEVEL = "INFO"

# Maximum log file size (MB) before rotation
LOG_MAX_SIZE_MB = 10

# Number of backup log files to keep
LOG_BACKUP_COUNT = 3

