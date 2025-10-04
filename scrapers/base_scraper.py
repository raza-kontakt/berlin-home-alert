"""
Abstract base class for apartment scrapers.
"""

from abc import ABC, abstractmethod
from typing import List, Optional
import time
import random
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from database.models import Apartment
from utils.logger import get_logger


class BaseScraper(ABC):
    """Abstract base class for all apartment scrapers."""
    
    def __init__(self, config):
        """
        Initialize base scraper.
        
        Args:
            config: Configuration module with preferences
        """
        self.config = config
        self.logger = get_logger(self.__class__.__name__)
        self.session = self._create_session()
        self.last_request_time = 0
    
    def _create_session(self) -> requests.Session:
        """
        Create a requests session with retry logic and proper headers.
        
        Returns:
            Configured requests session
        """
        session = requests.Session()
        
        # Retry strategy
        retry_strategy = Retry(
            total=self.config.MAX_RETRIES,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "POST"]
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        
        # Set headers
        session.headers.update({
            'User-Agent': self.config.USER_AGENT,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'de-DE,de;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
        return session
    
    def _rate_limit(self):
        """Implement rate limiting between requests."""
        current_time = time.time()
        time_since_last_request = current_time - self.last_request_time
        
        if time_since_last_request < self.config.REQUEST_DELAY_SECONDS:
            sleep_time = self.config.REQUEST_DELAY_SECONDS - time_since_last_request
            # Add small random jitter
            sleep_time += random.uniform(0, 0.5)
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
    
    def _make_request(self, url: str, method: str = "GET", **kwargs) -> Optional[requests.Response]:
        """
        Make an HTTP request with rate limiting and error handling.
        
        Args:
            url: URL to request
            method: HTTP method
            **kwargs: Additional arguments for requests
            
        Returns:
            Response object or None if request failed
        """
        self._rate_limit()
        
        try:
            self.logger.debug(f"Making {method} request to: {url}")
            
            if 'timeout' not in kwargs:
                kwargs['timeout'] = self.config.REQUEST_TIMEOUT
            
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            
            return response
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Request failed for {url}: {e}")
            return None
    
    @abstractmethod
    def build_search_url(self) -> str:
        """
        Build the search URL based on user preferences.
        
        Returns:
            Search URL string
        """
        pass
    
    @abstractmethod
    def fetch_listings(self) -> List[Apartment]:
        """
        Fetch apartment listings from the source.
        
        Returns:
            List of Apartment objects
        """
        pass
    
    @abstractmethod
    def parse_listing(self, listing_data) -> Optional[Apartment]:
        """
        Parse a single listing into an Apartment object.
        
        Args:
            listing_data: Raw listing data (HTML element, JSON object, etc.)
            
        Returns:
            Apartment object or None if parsing failed
        """
        pass
    
    @abstractmethod
    def extract_listing_id(self, listing_data) -> Optional[str]:
        """
        Extract unique listing ID from listing data.
        
        Args:
            listing_data: Raw listing data
            
        Returns:
            Unique listing ID or None
        """
        pass
    
    def get_source_name(self) -> str:
        """
        Get the name of this scraper's source.
        
        Returns:
            Source name string
        """
        return self.__class__.__name__.replace('Scraper', '').lower()
    
    def scrape(self) -> List[Apartment]:
        """
        Main scraping method that orchestrates the entire process.
        
        Returns:
            List of scraped Apartment objects
        """
        try:
            self.logger.info(f"Starting scrape for {self.get_source_name()}")
            apartments = self.fetch_listings()
            self.logger.info(f"Found {len(apartments)} apartments from {self.get_source_name()}")
            return apartments
            
        except Exception as e:
            self.logger.error(f"Scraping failed for {self.get_source_name()}: {e}", exc_info=True)
            return []
    
    def close(self):
        """Close the session and cleanup resources."""
        if self.session:
            self.session.close()

