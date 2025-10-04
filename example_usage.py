#!/usr/bin/env python3
"""
Example usage script demonstrating how to interact with the database
and use various features of the apartment alert system.
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from database.db_manager import DatabaseManager
from database.models import Apartment
import config.preferences as config


def example_query_apartments():
    """Example: Query apartments from database."""
    print("\n" + "="*70)
    print("Example 1: Querying Apartments")
    print("="*70)
    
    with DatabaseManager(config.DATABASE_PATH) as db:
        # Get all apartments
        all_apartments = db.get_all_apartments(limit=5)
        print(f"\nFound {len(all_apartments)} apartments (showing first 5):\n")
        
        for apt in all_apartments:
            print(f"  • {apt.title}")
            print(f"    District: {apt.district}, Rent: €{apt.rent_warm}, Size: {apt.size_sqm}m²")
            print(f"    URL: {apt.url}")
            print(f"    Match Score: {apt.match_score}%\n")


def example_filter_apartments():
    """Example: Filter apartments by criteria."""
    print("\n" + "="*70)
    print("Example 2: Filtering Apartments")
    print("="*70)
    
    with DatabaseManager(config.DATABASE_PATH) as db:
        # Query apartments in specific district with rent limit
        filters = {
            'district': 'Kreuzberg',
        }
        
        apartments = db.query_apartments(filters)
        print(f"\nApartments in Kreuzberg: {len(apartments)}\n")
        
        for apt in apartments[:3]:  # Show first 3
            print(f"  • {apt.title}")
            print(f"    Rent: €{apt.rent_warm}, Size: {apt.size_sqm}m²\n")


def example_statistics():
    """Example: Get database statistics."""
    print("\n" + "="*70)
    print("Example 3: Database Statistics")
    print("="*70)
    
    with DatabaseManager(config.DATABASE_PATH) as db:
        stats = db.get_statistics()
        
        print("\nDatabase Statistics:")
        print(f"  Total apartments: {stats['total_apartments']}")
        print(f"  New today: {stats['new_today']}")
        print(f"  Notified: {stats['notified']}")
        print(f"  Average warm rent: €{stats['average_rent_warm']}")
        print(f"\nBy source:")
        for source, count in stats['by_source'].items():
            print(f"    {source}: {count}")


def example_export_data():
    """Example: Export data to files."""
    print("\n" + "="*70)
    print("Example 4: Exporting Data")
    print("="*70)
    
    with DatabaseManager(config.DATABASE_PATH) as db:
        # Export to JSON
        json_file = "apartments_export.json"
        db.export_to_json(json_file)
        print(f"\n✓ Exported to {json_file}")
        
        # Export to CSV
        csv_file = "apartments_export.csv"
        db.export_to_csv(csv_file)
        print(f"✓ Exported to {csv_file}")


def example_create_apartment():
    """Example: Manually create and store an apartment (for testing)."""
    print("\n" + "="*70)
    print("Example 5: Creating a Test Apartment")
    print("="*70)
    
    # Create a test apartment
    test_apartment = Apartment(
        listing_id="TEST123456",
        source="test",
        url="https://example.com/apartment/123456",
        title="Beautiful 2-Room Apartment in Kreuzberg",
        address="Oranienstraße 123, 10999 Berlin",
        district="Kreuzberg",
        postal_code="10999",
        rent_warm=950.0,
        rent_cold=800.0,
        additional_costs=150.0,
        size_sqm=55.0,
        rooms=2.0,
        apartment_type="2-Zimmer-Wohnung",
        available_from="2025-11-01",
        description="Lovely apartment with balcony in vibrant Kreuzberg",
        balcony=True,
        pets_allowed=False,
        match_score=85
    )
    
    with DatabaseManager(config.DATABASE_PATH) as db:
        try:
            # Check if exists
            if db.apartment_exists(test_apartment.listing_id, test_apartment.source):
                print("\n⚠ Test apartment already exists in database")
            else:
                # Insert
                apt_id = db.insert_apartment(test_apartment)
                print(f"\n✓ Test apartment created with ID: {apt_id}")
                print(f"  Title: {test_apartment.title}")
                print(f"  District: {test_apartment.district}")
                print(f"  Rent: €{test_apartment.rent_warm}")
        except Exception as e:
            print(f"\n✗ Error: {e}")


def example_best_matches():
    """Example: Find best matching apartments."""
    print("\n" + "="*70)
    print("Example 6: Best Matching Apartments")
    print("="*70)
    
    with DatabaseManager(config.DATABASE_PATH) as db:
        apartments = db.get_all_apartments()
        
        # Sort by match score
        sorted_apartments = sorted(
            apartments,
            key=lambda x: x.match_score if x.match_score else 0,
            reverse=True
        )
        
        print(f"\nTop 5 Best Matches:\n")
        for i, apt in enumerate(sorted_apartments[:5], 1):
            print(f"{i}. {apt.title}")
            print(f"   Score: {apt.match_score}% | {apt.district} | €{apt.rent_warm}")
            print(f"   {apt.url}\n")


def example_recent_apartments():
    """Example: Show most recent apartments."""
    print("\n" + "="*70)
    print("Example 7: Most Recent Apartments")
    print("="*70)
    
    with DatabaseManager(config.DATABASE_PATH) as db:
        apartments = db.get_all_apartments(limit=5)
        
        print(f"\nMost Recent 5 Apartments:\n")
        for apt in apartments:
            print(f"  • {apt.title}")
            print(f"    Added: {apt.first_seen}")
            print(f"    {apt.district} | €{apt.rent_warm} | {apt.size_sqm}m²\n")


def main():
    """Run all examples."""
    print("\n" + "#"*70)
    print("# Berlin Apartment Alert System - Example Usage")
    print("#"*70)
    
    # Check if database exists
    if not Path(config.DATABASE_PATH).exists():
        print("\n⚠ Database not found. Run 'python main.py --once' first to create it.")
        print("   Or run Example 5 to create a test apartment.")
        
        # Offer to create test apartment
        response = input("\nCreate a test apartment? (y/n): ")
        if response.lower() == 'y':
            example_create_apartment()
    
    # Run examples
    try:
        example_statistics()
        example_query_apartments()
        example_filter_apartments()
        example_best_matches()
        example_recent_apartments()
        example_export_data()
        
        print("\n" + "="*70)
        print("✓ All examples completed successfully!")
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\n✗ Error running examples: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

