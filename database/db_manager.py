"""
SQLite database manager for apartment listings.
"""

import sqlite3
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
import json
from pathlib import Path

from database.models import Apartment, APARTMENT_TABLE_SCHEMA


class DatabaseManager:
    """Manages all database operations for apartment listings."""
    
    def __init__(self, db_path: str = "apartments.db"):
        """
        Initialize database manager.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.connection = None
        self._initialize_database()
    
    def _initialize_database(self):
        """Create database and tables if they don't exist."""
        self.connection = sqlite3.connect(self.db_path, check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        cursor = self.connection.cursor()
        cursor.executescript(APARTMENT_TABLE_SCHEMA)
        self.connection.commit()
    
    def insert_apartment(self, apartment: Apartment) -> int:
        """
        Insert a new apartment into the database.
        
        Args:
            apartment: Apartment object to insert
            
        Returns:
            The ID of the inserted apartment
            
        Raises:
            sqlite3.IntegrityError: If apartment already exists
        """
        now = datetime.now().isoformat()
        apartment.first_seen = now
        apartment.created_at = now
        apartment.updated_at = now
        
        data = apartment.to_dict()
        del data['id']  # Auto-increment
        
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['?' for _ in data])
        
        query = f"INSERT INTO apartments ({columns}) VALUES ({placeholders})"
        
        cursor = self.connection.cursor()
        cursor.execute(query, list(data.values()))
        self.connection.commit()
        
        return cursor.lastrowid
    
    def apartment_exists(self, listing_id: str, source: str) -> bool:
        """
        Check if an apartment already exists in the database.
        
        Args:
            listing_id: Unique listing ID from the source
            source: Source website name
            
        Returns:
            True if apartment exists, False otherwise
        """
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT COUNT(*) FROM apartments WHERE listing_id = ? AND source = ?",
            (listing_id, source)
        )
        count = cursor.fetchone()[0]
        return count > 0
    
    def mark_as_notified(self, listing_id: str, source: str):
        """
        Mark an apartment as notified.
        
        Args:
            listing_id: Unique listing ID from the source
            source: Source website name
        """
        cursor = self.connection.cursor()
        cursor.execute(
            "UPDATE apartments SET notified = 1, updated_at = ? WHERE listing_id = ? AND source = ?",
            (datetime.now().isoformat(), listing_id, source)
        )
        self.connection.commit()
    
    def get_apartment(self, listing_id: str, source: str) -> Optional[Apartment]:
        """
        Retrieve a specific apartment from the database.
        
        Args:
            listing_id: Unique listing ID from the source
            source: Source website name
            
        Returns:
            Apartment object if found, None otherwise
        """
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT * FROM apartments WHERE listing_id = ? AND source = ?",
            (listing_id, source)
        )
        row = cursor.fetchone()
        
        if row:
            return Apartment.from_dict(dict(row))
        return None
    
    def get_all_apartments(self, limit: Optional[int] = None) -> List[Apartment]:
        """
        Get all apartments from the database.
        
        Args:
            limit: Maximum number of apartments to return
            
        Returns:
            List of Apartment objects
        """
        cursor = self.connection.cursor()
        query = "SELECT * FROM apartments ORDER BY first_seen DESC"
        
        if limit:
            query += f" LIMIT {limit}"
        
        cursor.execute(query)
        rows = cursor.fetchall()
        
        return [Apartment.from_dict(dict(row)) for row in rows]
    
    def query_apartments(self, filters: Dict[str, Any]) -> List[Apartment]:
        """
        Query apartments with specific filters.
        
        Args:
            filters: Dictionary of field names and values to filter by
            
        Returns:
            List of matching Apartment objects
        """
        conditions = []
        values = []
        
        for field, value in filters.items():
            if value is not None:
                if isinstance(value, (list, tuple)):
                    placeholders = ', '.join(['?' for _ in value])
                    conditions.append(f"{field} IN ({placeholders})")
                    values.extend(value)
                else:
                    conditions.append(f"{field} = ?")
                    values.append(value)
        
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        query = f"SELECT * FROM apartments WHERE {where_clause} ORDER BY first_seen DESC"
        
        cursor = self.connection.cursor()
        cursor.execute(query, values)
        rows = cursor.fetchall()
        
        return [Apartment.from_dict(dict(row)) for row in rows]
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get database statistics.
        
        Returns:
            Dictionary with various statistics
        """
        cursor = self.connection.cursor()
        
        # Total apartments
        cursor.execute("SELECT COUNT(*) FROM apartments")
        total = cursor.fetchone()[0]
        
        # New today
        today = datetime.now().date().isoformat()
        cursor.execute("SELECT COUNT(*) FROM apartments WHERE DATE(first_seen) = ?", (today,))
        new_today = cursor.fetchone()[0]
        
        # Notified
        cursor.execute("SELECT COUNT(*) FROM apartments WHERE notified = 1")
        notified = cursor.fetchone()[0]
        
        # By source
        cursor.execute("SELECT source, COUNT(*) FROM apartments GROUP BY source")
        by_source = dict(cursor.fetchall())
        
        # Average rent
        cursor.execute("SELECT AVG(rent_warm) FROM apartments WHERE rent_warm IS NOT NULL")
        avg_rent = cursor.fetchone()[0]
        
        return {
            'total_apartments': total,
            'new_today': new_today,
            'notified': notified,
            'by_source': by_source,
            'average_rent_warm': round(avg_rent, 2) if avg_rent else None
        }
    
    def cleanup_old_listings(self, days: int):
        """
        Delete listings older than specified days.
        
        Args:
            days: Number of days to retain listings
        """
        if days <= 0:
            return  # Don't delete if days is 0 or negative
        
        cutoff_date = (datetime.now() - timedelta(days=days)).isoformat()
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM apartments WHERE first_seen < ?", (cutoff_date,))
        deleted_count = cursor.rowcount
        self.connection.commit()
        
        return deleted_count
    
    def export_to_json(self, filepath: str, filters: Optional[Dict[str, Any]] = None):
        """
        Export apartments to JSON file.
        
        Args:
            filepath: Path to output JSON file
            filters: Optional filters to apply
        """
        apartments = self.query_apartments(filters) if filters else self.get_all_apartments()
        
        data = [apt.to_dict() for apt in apartments]
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def export_to_csv(self, filepath: str, filters: Optional[Dict[str, Any]] = None):
        """
        Export apartments to CSV file.
        
        Args:
            filepath: Path to output CSV file
            filters: Optional filters to apply
        """
        import csv
        
        apartments = self.query_apartments(filters) if filters else self.get_all_apartments()
        
        if not apartments:
            return
        
        # Get all fields from first apartment
        fieldnames = list(apartments[0].to_dict().keys())
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for apt in apartments:
                writer.writerow(apt.to_dict())
    
    def close(self):
        """Close database connection."""
        if self.connection:
            self.connection.close()
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()

