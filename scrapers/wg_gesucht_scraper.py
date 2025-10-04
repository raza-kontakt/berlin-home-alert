"""
Scraper for WG-Gesucht (wg-gesucht.de).
Note: This is a demonstration implementation. The actual website structure
may require adjustments based on current HTML structure.
"""

from typing import List, Optional
from bs4 import BeautifulSoup
import re

from scrapers.base_scraper import BaseScraper
from database.models import Apartment
from utils.helpers import (
    parse_price, parse_size, parse_rooms, normalize_district,
    extract_postal_code, parse_german_date, clean_text
)


class WgGesuchtScraper(BaseScraper):
    """Scraper for WG-Gesucht website."""
    
    BASE_URL = "https://www.wg-gesucht.de"
    
    def build_search_url(self) -> str:
        """
        Build search URL based on preferences.
        
        Returns:
            Search URL for WG-Gesucht
        """
        # Berlin city code is 8 on WG-Gesucht
        base_search = f"{self.BASE_URL}/wohnungen-in-Berlin.8.2.1.0.html"
        
        # WG-Gesucht uses filter parameters
        # This is a simplified version
        params = []
        
        # Rent
        if self.config.MAX_RENT_WARM:
            params.append(f"rent_types[]=2")  # Warm rent
            params.append(f"rMax={int(self.config.MAX_RENT_WARM)}")
        
        # Size
        if self.config.MIN_SIZE_SQM:
            params.append(f"sMin={int(self.config.MIN_SIZE_SQM)}")
        
        # Combine parameters
        if params:
            param_string = "?" + "&".join(params)
            return base_search.replace(".html", f".html{param_string}")
        
        return base_search
    
    def fetch_listings(self) -> List[Apartment]:
        """
        Fetch apartment listings from WG-Gesucht.
        
        Returns:
            List of Apartment objects
        """
        apartments = []
        
        url = self.build_search_url()
        self.logger.info(f"Fetching from: {url}")
        
        response = self._make_request(url)
        
        if not response:
            self.logger.warning("Failed to fetch listings from WG-Gesucht")
            return apartments
        
        # Parse HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find listing containers
        # WG-Gesucht typically uses div with class "offer_list_item"
        listing_elements = soup.find_all('div', class_=re.compile(r'offer_list_item|wgg_card'))
        
        self.logger.debug(f"Found {len(listing_elements)} listing elements")
        
        for element in listing_elements[:self.config.MAX_RESULTS_PER_CHECK]:
            try:
                apartment = self.parse_listing(element)
                if apartment:
                    apartments.append(apartment)
            except Exception as e:
                self.logger.warning(f"Failed to parse listing: {e}")
                continue
        
        return apartments
    
    def parse_listing(self, listing_element) -> Optional[Apartment]:
        """
        Parse a listing element into an Apartment object.
        
        Args:
            listing_element: BeautifulSoup element containing listing data
            
        Returns:
            Apartment object or None
        """
        try:
            # Extract listing ID
            listing_id = self.extract_listing_id(listing_element)
            if not listing_id:
                return None
            
            # Title
            title_elem = listing_element.find(['h3', 'h4'], class_=re.compile(r'headline|truncate_title'))
            title = clean_text(title_elem.get_text()) if title_elem else None
            
            if not title:
                return None
            
            # URL
            link_elem = listing_element.find('a', href=True, class_=re.compile(r'detailansicht'))
            url = None
            if link_elem:
                href = link_elem['href']
                if href.startswith('/'):
                    url = self.BASE_URL + href
                elif href.startswith('http'):
                    url = href
            
            # Address/District
            address_elem = listing_element.find(['span', 'div'], class_=re.compile(r'col-xs-11|truncate_location'))
            address = clean_text(address_elem.get_text()) if address_elem else None
            
            district = None
            postal_code = None
            if address:
                # WG-Gesucht format is often "District (Neighborhood)"
                district_match = re.search(r'([A-Za-zäöüß\s-]+)', address)
                if district_match:
                    district = normalize_district(district_match.group(1))
                postal_code = extract_postal_code(address)
            
            # Rent
            rent_elem = listing_element.find('div', class_=re.compile(r'col-xs-3.*detail-size-price'))
            rent_warm = None
            if rent_elem:
                # WG-Gesucht usually shows warm rent
                rent_text = rent_elem.get_text()
                rent_warm = parse_price(rent_text)
            
            # Size
            size_elem = listing_element.find('div', class_=re.compile(r'col-xs-3.*detail-size'))
            size_sqm = None
            if size_elem:
                size_text = size_elem.get_text()
                size_sqm = parse_size(size_text)
            
            # Rooms - WG-Gesucht might not always show this for apartments
            rooms = None
            rooms_elem = listing_element.find(text=re.compile(r'\d+[,.]?\d*\s*(?:Zimmer|Zi\.)'))
            if rooms_elem:
                rooms = parse_rooms(str(rooms_elem))
            
            # Availability date
            date_elem = listing_element.find('div', class_=re.compile(r'col-xs-5.*availability'))
            available_from = None
            if date_elem:
                date_text = clean_text(date_elem.get_text())
                available_from = parse_german_date(date_text)
            
            # Create apartment object
            apartment = Apartment(
                listing_id=listing_id,
                source=self.get_source_name(),
                url=url or "",
                title=title,
                address=address,
                district=district,
                postal_code=postal_code,
                rent_warm=rent_warm,
                size_sqm=size_sqm,
                rooms=rooms,
                available_from=available_from
            )
            
            return apartment
            
        except Exception as e:
            self.logger.error(f"Error parsing listing: {e}", exc_info=True)
            return None
    
    def extract_listing_id(self, listing_element) -> Optional[str]:
        """
        Extract unique listing ID from element.
        
        Args:
            listing_element: BeautifulSoup element
            
        Returns:
            Listing ID or None
        """
        # Try to get ID from data attribute
        listing_id = listing_element.get('data-id') or listing_element.get('id')
        
        if listing_id:
            # Clean up if needed
            listing_id = re.sub(r'\D', '', str(listing_id))
            if listing_id:
                return listing_id
        
        # Try to extract from link
        link = listing_element.find('a', href=True)
        if link:
            href = link['href']
            # Extract ID from URL pattern like /wohnung.1234567.html
            match = re.search(r'\.(\d+)\.html', href)
            if match:
                return match.group(1)
        
        return None

