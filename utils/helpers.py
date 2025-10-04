"""
Utility helper functions for data processing and validation.
"""

import re
from datetime import datetime
from typing import Optional, Union
from urllib.parse import urlparse


def clean_text(text: Optional[str]) -> Optional[str]:
    """
    Clean and normalize text by removing extra whitespace and special characters.
    
    Args:
        text: Input text string
        
    Returns:
        Cleaned text or None if input was None
    """
    if not text:
        return None
    
    # Remove extra whitespace
    text = ' '.join(text.split())
    
    # Remove zero-width characters and other invisible characters
    text = re.sub(r'[\u200b-\u200f\u202a-\u202e\ufeff]', '', text)
    
    return text.strip()


def parse_german_date(date_str: Optional[str]) -> Optional[str]:
    """
    Parse German date formats and convert to ISO format (YYYY-MM-DD).
    
    Args:
        date_str: Date string in various German formats
        
    Returns:
        ISO formatted date string or None if parsing fails
    """
    if not date_str:
        return None
    
    date_str = clean_text(date_str)
    
    # Common German date patterns
    patterns = [
        (r'(\d{1,2})\.(\d{1,2})\.(\d{4})', '%d.%m.%Y'),  # 01.12.2025
        (r'(\d{4})-(\d{2})-(\d{2})', '%Y-%m-%d'),        # 2025-12-01
        (r'(\d{1,2})/(\d{1,2})/(\d{4})', '%d/%m/%Y'),   # 01/12/2025
    ]
    
    for pattern, date_format in patterns:
        match = re.search(pattern, date_str)
        if match:
            try:
                if date_format == '%d.%m.%Y':
                    day, month, year = match.groups()
                    date_obj = datetime(int(year), int(month), int(day))
                elif date_format == '%d/%m/%Y':
                    day, month, year = match.groups()
                    date_obj = datetime(int(year), int(month), int(day))
                else:
                    date_obj = datetime.strptime(match.group(0), date_format)
                
                return date_obj.date().isoformat()
            except (ValueError, AttributeError):
                continue
    
    # Handle relative dates
    date_str_lower = date_str.lower()
    if 'sofort' in date_str_lower or 'ab sofort' in date_str_lower:
        return datetime.now().date().isoformat()
    
    return None


def extract_postal_code(address: Optional[str]) -> Optional[str]:
    """
    Extract postal code from address string.
    
    Args:
        address: Address string
        
    Returns:
        Postal code or None if not found
    """
    if not address:
        return None
    
    # Berlin postal codes are 5 digits starting with 1
    match = re.search(r'\b(1\d{4})\b', address)
    if match:
        return match.group(1)
    
    return None


def parse_price(price_str: Optional[str]) -> Optional[float]:
    """
    Parse price string and convert to float.
    
    Args:
        price_str: Price string (e.g., "€1,200.50", "1.200,50 EUR")
        
    Returns:
        Price as float or None if parsing fails
    """
    if not price_str:
        return None
    
    # Remove currency symbols and text
    price_str = re.sub(r'[€$£]|EUR|CHF', '', str(price_str))
    price_str = clean_text(price_str)
    
    if not price_str:
        return None
    
    # Handle German number format (1.234,56)
    if ',' in price_str and '.' in price_str:
        # If both exist, assume German format
        price_str = price_str.replace('.', '').replace(',', '.')
    elif ',' in price_str:
        # Only comma, could be German decimal
        price_str = price_str.replace(',', '.')
    
    # Extract numeric value
    match = re.search(r'(\d+(?:\.\d+)?)', price_str)
    if match:
        try:
            return float(match.group(1))
        except ValueError:
            return None
    
    return None


def parse_size(size_str: Optional[str]) -> Optional[float]:
    """
    Parse size string and extract square meters.
    
    Args:
        size_str: Size string (e.g., "45 m²", "45m2", "45 qm")
        
    Returns:
        Size in square meters or None if parsing fails
    """
    if not size_str:
        return None
    
    # Extract numeric value before m², m2, qm
    match = re.search(r'(\d+(?:[.,]\d+)?)\s*(?:m²|m2|qm)', str(size_str), re.IGNORECASE)
    if match:
        value = match.group(1).replace(',', '.')
        try:
            return float(value)
        except ValueError:
            return None
    
    return None


def parse_rooms(rooms_str: Optional[str]) -> Optional[float]:
    """
    Parse rooms string and extract number of rooms.
    
    Args:
        rooms_str: Rooms string (e.g., "2 Zimmer", "2.5", "3")
        
    Returns:
        Number of rooms or None if parsing fails
    """
    if not rooms_str:
        return None
    
    # Extract numeric value
    match = re.search(r'(\d+(?:[.,]\d+)?)', str(rooms_str))
    if match:
        value = match.group(1).replace(',', '.')
        try:
            return float(value)
        except ValueError:
            return None
    
    return None


def normalize_district(district: Optional[str]) -> Optional[str]:
    """
    Normalize Berlin district names.
    
    Args:
        district: District name
        
    Returns:
        Normalized district name
    """
    if not district:
        return None
    
    district = clean_text(district)
    
    # Remove "Berlin-" prefix
    district = re.sub(r'^Berlin[- ]', '', district, flags=re.IGNORECASE)
    
    # Capitalize properly
    district = district.title()
    
    # Common variations
    replacements = {
        'Prenzlauer-Berg': 'Prenzlauer Berg',
        'Prenzlauerberg': 'Prenzlauer Berg',
    }
    
    for old, new in replacements.items():
        if old.lower() == district.lower():
            return new
    
    return district


def calculate_match_score(apartment, preferences) -> int:
    """
    Calculate how well an apartment matches user preferences.
    
    Args:
        apartment: Apartment object
        preferences: Config preferences module
        
    Returns:
        Match score from 0-100
    """
    score = 0
    max_score = 0
    
    # District match (weight: 20)
    max_score += 20
    if apartment.district:
        normalized_district = normalize_district(apartment.district)
        if any(normalize_district(d) == normalized_district for d in preferences.DISTRICTS):
            score += 20
    
    # Rent within budget (weight: 30)
    max_score += 30
    if apartment.rent_warm:
        if preferences.MIN_RENT_WARM <= apartment.rent_warm <= preferences.MAX_RENT_WARM:
            score += 30
        elif apartment.rent_warm < preferences.MIN_RENT_WARM:
            score += 15  # Too cheap, might be suspicious
        # Too expensive gets 0 points
    
    # Size within preferences (weight: 15)
    max_score += 15
    if apartment.size_sqm:
        if preferences.MIN_SIZE_SQM <= apartment.size_sqm <= preferences.MAX_SIZE_SQM:
            score += 15
        elif apartment.size_sqm < preferences.MIN_SIZE_SQM:
            # Partial points if close
            diff = preferences.MIN_SIZE_SQM - apartment.size_sqm
            if diff <= 10:
                score += 10
    
    # Rooms match (weight: 15)
    max_score += 15
    if apartment.rooms:
        if preferences.MIN_ROOMS <= apartment.rooms <= preferences.MAX_ROOMS:
            score += 15
    
    # Required features (weight: 20)
    max_score += 20
    feature_score = 20
    
    if preferences.REQUIRE_FURNISHED is not None:
        if apartment.furnished == preferences.REQUIRE_FURNISHED:
            pass  # Keep points
        else:
            feature_score -= 5
    
    if preferences.REQUIRE_PETS_ALLOWED is not None:
        if apartment.pets_allowed == preferences.REQUIRE_PETS_ALLOWED:
            pass
        else:
            feature_score -= 5
    
    if preferences.REQUIRE_BALCONY:
        if apartment.balcony:
            pass
        else:
            feature_score -= 5
    
    score += max(0, feature_score)
    
    # Normalize to 0-100
    if max_score > 0:
        return int((score / max_score) * 100)
    
    return 50  # Default score if we can't calculate


def format_currency(amount: Optional[float], currency: str = "€") -> str:
    """
    Format currency for display.
    
    Args:
        amount: Amount to format
        currency: Currency symbol
        
    Returns:
        Formatted currency string
    """
    if amount is None:
        return "N/A"
    
    return f"{currency}{amount:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def validate_url(url: Optional[str]) -> bool:
    """
    Validate if a string is a valid URL.
    
    Args:
        url: URL string to validate
        
    Returns:
        True if valid URL, False otherwise
    """
    if not url:
        return False
    
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except Exception:
        return False


def truncate_text(text: Optional[str], max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate text to maximum length.
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add if truncated
        
    Returns:
        Truncated text
    """
    if not text:
        return ""
    
    text = clean_text(text)
    
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix

