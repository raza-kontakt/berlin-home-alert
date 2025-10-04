"""
Data models and schemas for apartment listings.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
import json


@dataclass
class Apartment:
    """
    Data model representing an apartment listing.
    """
    # Identifiers
    listing_id: str
    source: str
    url: str
    
    # Basic information
    title: str
    address: Optional[str] = None
    district: Optional[str] = None
    postal_code: Optional[str] = None
    
    # Financial details
    rent_cold: Optional[float] = None
    rent_warm: Optional[float] = None
    additional_costs: Optional[float] = None
    
    # Physical characteristics
    size_sqm: Optional[float] = None
    rooms: Optional[float] = None
    apartment_type: Optional[str] = None
    
    # Availability
    available_from: Optional[str] = None
    
    # Details
    description: Optional[str] = None
    contact_info: Optional[str] = None
    
    # Features
    furnished: Optional[bool] = None
    pets_allowed: Optional[bool] = None
    balcony: Optional[bool] = None
    terrace: Optional[bool] = None
    garden: Optional[bool] = None
    elevator: Optional[bool] = None
    floor: Optional[int] = None
    
    # Media
    image_urls: List[str] = field(default_factory=list)
    
    # Metadata
    posted_date: Optional[str] = None
    first_seen: Optional[str] = None
    notified: bool = False
    match_score: Optional[int] = None
    
    # Database fields
    id: Optional[int] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    
    def to_dict(self) -> dict:
        """Convert apartment to dictionary."""
        return {
            'id': self.id,
            'listing_id': self.listing_id,
            'source': self.source,
            'url': self.url,
            'title': self.title,
            'address': self.address,
            'district': self.district,
            'postal_code': self.postal_code,
            'rent_cold': self.rent_cold,
            'rent_warm': self.rent_warm,
            'additional_costs': self.additional_costs,
            'size_sqm': self.size_sqm,
            'rooms': self.rooms,
            'apartment_type': self.apartment_type,
            'available_from': self.available_from,
            'description': self.description,
            'contact_info': self.contact_info,
            'furnished': self.furnished,
            'pets_allowed': self.pets_allowed,
            'balcony': self.balcony,
            'terrace': self.terrace,
            'garden': self.garden,
            'elevator': self.elevator,
            'floor': self.floor,
            'image_urls': json.dumps(self.image_urls) if self.image_urls else None,
            'posted_date': self.posted_date,
            'first_seen': self.first_seen,
            'notified': self.notified,
            'match_score': self.match_score,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Apartment':
        """Create apartment from dictionary."""
        # Handle image_urls JSON deserialization
        if isinstance(data.get('image_urls'), str):
            try:
                data['image_urls'] = json.loads(data['image_urls'])
            except (json.JSONDecodeError, TypeError):
                data['image_urls'] = []
        
        return cls(**data)
    
    def __str__(self) -> str:
        """String representation of apartment."""
        return (f"Apartment(title='{self.title}', district={self.district}, "
                f"rent_warm=€{self.rent_warm}, size={self.size_sqm}m², "
                f"rooms={self.rooms}, source={self.source})")


# Database schema as SQL
APARTMENT_TABLE_SCHEMA = """
CREATE TABLE IF NOT EXISTS apartments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    listing_id TEXT NOT NULL,
    source TEXT NOT NULL,
    url TEXT NOT NULL,
    title TEXT NOT NULL,
    address TEXT,
    district TEXT,
    postal_code TEXT,
    rent_cold REAL,
    rent_warm REAL,
    additional_costs REAL,
    size_sqm REAL,
    rooms REAL,
    apartment_type TEXT,
    available_from TEXT,
    description TEXT,
    contact_info TEXT,
    furnished INTEGER,
    pets_allowed INTEGER,
    balcony INTEGER,
    terrace INTEGER,
    garden INTEGER,
    elevator INTEGER,
    floor INTEGER,
    image_urls TEXT,
    posted_date TEXT,
    first_seen TEXT NOT NULL,
    notified INTEGER DEFAULT 0,
    match_score INTEGER,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(listing_id, source)
);

CREATE INDEX IF NOT EXISTS idx_listing_id ON apartments(listing_id);
CREATE INDEX IF NOT EXISTS idx_source ON apartments(source);
CREATE INDEX IF NOT EXISTS idx_district ON apartments(district);
CREATE INDEX IF NOT EXISTS idx_rent_warm ON apartments(rent_warm);
CREATE INDEX IF NOT EXISTS idx_first_seen ON apartments(first_seen);
CREATE INDEX IF NOT EXISTS idx_notified ON apartments(notified);
"""

