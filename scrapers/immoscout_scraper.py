"""
Scraper for ImmobilienScout24 (immobilienscout24.de).
Note: This is a demonstration implementation. ImmobilienScout24 has anti-scraping
measures and requires authentication for their API. A production implementation
would need to use their official API or Selenium for JavaScript rendering.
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


class ImmoscoutScraper(BaseScraper):
    """Scraper for ImmobilienScout24 website."""
    
    BASE_URL = "https://www.immobilienscout24.de"
    
    def build_search_url(self) -> str:
        """
        Build search URL based on preferences.
        
        Returns:
            Search URL for ImmobilienScout24
        """
        # Note: This is a simplified URL structure
        # Real implementation would need proper URL encoding and parameter handling
        
        base_search = f"{self.BASE_URL}/Suche/de/berlin/berlin/wohnung-mieten"
        
        params = []
        
        # Price range
        if self.config.MAX_RENT_WARM:
            params.append(f"price=-{int(self.config.MAX_RENT_WARM)}")
        
        # Size range
        if self.config.MIN_SIZE_SQM:
            params.append(f"livingspace={int(self.config.MIN_SIZE_SQM)}-")
        
        # Rooms
        if self.config.MIN_ROOMS:
            params.append(f"numberofrooms={self.config.MIN_ROOMS}-")
        
        # Combine parameters
        if params:
            param_string = "?" + "&".join(params)
            return base_search + param_string
        
        return base_search
    
    def fetch_listings(self) -> List[Apartment]:
        """
        Fetch apartment listings from ImmobilienScout24.
        
        Returns:
            List of Apartment objects
        """
        apartments = []
        
        url = self.build_search_url()
        self.logger.info(f"Fetching from: {url}")
        
        response = self._make_request(url)
        
        if not response:
            self.logger.warning("Failed to fetch listings from ImmobilienScout24")
            return apartments
        
        # Parse HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find listing containers
        # Note: These selectors are examples and may need to be updated
        listing_elements = soup.find_all('li', class_=re.compile(r'result-list__listing|ResultItem'))
        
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
            title_elem = listing_element.find(['h2', 'h3', 'h5'], class_=re.compile(r'result-list-entry__brand-title|title'))
            title = clean_text(title_elem.get_text()) if title_elem else None
            
            if not title:
                return None
            
            # URL
            link_elem = listing_element.find('a', href=True)
            url = None
            if link_elem:
                href = link_elem['href']
                if href.startswith('/'):
                    url = self.BASE_URL + href
                elif href.startswith('http'):
                    url = href
            
            # Address/District
            address_elem = listing_element.find('div', class_=re.compile(r'result-list-entry__address|address'))
            address = clean_text(address_elem.get_text()) if address_elem else None
            
            district = None
            postal_code = None
            if address:
                district = normalize_district(address.split(',')[0] if ',' in address else address)
                postal_code = extract_postal_code(address)
            
            # Price (Warm rent)
            price_elem = listing_element.find('dd', class_=re.compile(r'result-list-entry__primary-criterion|price'))
            rent_warm = None
            if price_elem:
                rent_warm = parse_price(price_elem.get_text())
            
            # Size
            size_elem = listing_element.find('dd', class_=re.compile(r'font-nowrap'))
            size_sqm = None
            if size_elem:
                size_text = size_elem.get_text()
                if 'm²' in size_text or 'm2' in size_text:
                    size_sqm = parse_size(size_text)
            
            # Rooms
            rooms_elem = listing_element.find(text=re.compile(r'\d+[,.]?\d*\s*Zimmer'))
            rooms = None
            if rooms_elem:
                rooms = parse_rooms(str(rooms_elem))
            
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
                rooms=rooms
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
        listing_id = listing_element.get('data-id')
        
        if not listing_id:
            # Try to extract from link
            link = listing_element.find('a', href=True)
            if link:
                href = link['href']
                # Extract ID from URL pattern like /expose/123456
                match = re.search(r'/expose/(\d+)', href)
                if match:
                    listing_id = match.group(1)
        
        return listing_id

