"""
Web Scraping Service for College Chatbot
Provides intelligent web scraping capabilities for real-time information
"""

import requests
from bs4 import BeautifulSoup
import logging
from typing import Dict, List, Any, Optional, Tuple
import time
import json
from urllib.parse import urljoin, urlparse
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
from datetime import datetime, timedelta
import hashlib
import os

logger = logging.getLogger(__name__)

class WebScrapingService:
    """
    Intelligent web scraping service with caching, rate limiting, and error handling
    """
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
        self.cache = {}
        self.cache_duration = 3600  # 1 hour cache
        self.rate_limit_delay = 1  # 1 second between requests
        self.last_request_time = 0
        
        # Initialize Selenium driver for dynamic content
        self.driver = None
        self._init_selenium()
        
        # Load scraping configurations
        self.scraping_configs = self._load_scraping_configs()
        
    def _init_selenium(self):
        """Initialize Selenium WebDriver for dynamic content scraping"""
        try:
            chrome_options = Options()
            chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            logger.info("Selenium WebDriver initialized successfully")
        except Exception as e:
            logger.warning(f"Failed to initialize Selenium WebDriver: {e}")
            self.driver = None
    
    def _load_scraping_configs(self) -> Dict[str, Any]:
        """Load scraping configurations for different websites"""
        return {
            'tkrcet.ac.in': {
                'selectors': {
                    'news': ['.news-item', '.announcement', '.notice'],
                    'events': ['.event-item', '.upcoming-event', '.event-card'],
                    'results': ['.result-item', '.exam-result', '.grade-card'],
                    'notices': ['.notice-item', '.notification', '.alert'],
                    'academic': ['.academic-info', '.schedule', '.calendar']
                },
                'timeout': 10,
                'use_selenium': False
            },
            'results.college.edu': {
                'selectors': {
                    'results': ['.result-table', '.exam-results', '.grade-list'],
                    'notices': ['.notice-board', '.announcements']
                },
                'timeout': 15,
                'use_selenium': True
            },
            'student.college.edu': {
                'selectors': {
                    'attendance': ['.attendance-chart', '.attendance-summary'],
                    'grades': ['.grade-card', '.academic-record'],
                    'schedule': ['.timetable', '.class-schedule']
                },
                'timeout': 10,
                'use_selenium': True
            }
        }
    
    def _rate_limit(self):
        """Implement rate limiting to be respectful to websites"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.rate_limit_delay:
            time.sleep(self.rate_limit_delay - time_since_last)
        self.last_request_time = time.time()
    
    def _get_cache_key(self, url: str, content_type: str) -> str:
        """Generate cache key for URL and content type"""
        return hashlib.md5(f"{url}_{content_type}".encode()).hexdigest()
    
    def _is_cache_valid(self, cache_key: str) -> bool:
        """Check if cached data is still valid"""
        if cache_key not in self.cache:
            return False
        
        cached_time = self.cache[cache_key]['timestamp']
        return (datetime.now() - cached_time).seconds < self.cache_duration
    
    def _get_from_cache(self, cache_key: str) -> Optional[Dict]:
        """Get data from cache if valid"""
        if self._is_cache_valid(cache_key):
            return self.cache[cache_key]['data']
        return None
    
    def _save_to_cache(self, cache_key: str, data: Dict):
        """Save data to cache"""
        self.cache[cache_key] = {
            'data': data,
            'timestamp': datetime.now()
        }
    
    def _get_domain_config(self, url: str) -> Dict[str, Any]:
        """Get scraping configuration for a domain"""
        domain = urlparse(url).netloc.lower()
        return self.scraping_configs.get(domain, {
            'selectors': {
                'general': ['article', '.content', '.main', 'main']
            },
            'timeout': 10,
            'use_selenium': False
        })
    
    def scrape_with_requests(self, url: str, timeout: int = 10) -> Optional[BeautifulSoup]:
        """Scrape content using requests and BeautifulSoup"""
        try:
            self._rate_limit()
            response = self.session.get(url, timeout=timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            return soup
            
        except Exception as e:
            logger.error(f"Error scraping with requests: {e}")
            return None
    
    def scrape_with_selenium(self, url: str, timeout: int = 10) -> Optional[BeautifulSoup]:
        """Scrape dynamic content using Selenium"""
        if not self.driver:
            logger.warning("Selenium driver not available")
            return None
        
        try:
            self._rate_limit()
            self.driver.get(url)
            
            # Wait for page to load
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Get page source and parse with BeautifulSoup
            page_source = self.driver.page_source
            soup = BeautifulSoup(page_source, 'html.parser')
            return soup
            
        except Exception as e:
            logger.error(f"Error scraping with Selenium: {e}")
            return None
    
    def scrape_content(self, url: str, content_type: str = 'general') -> Optional[Dict[str, Any]]:
        """
        Main scraping method that intelligently chooses the best approach
        """
        cache_key = self._get_cache_key(url, content_type)
        cached_data = self._get_from_cache(cache_key)
        if cached_data:
            logger.info(f"Returning cached data for {url}")
            return cached_data
        
        # Get domain configuration
        config = self._get_domain_config(url)
        timeout = config.get('timeout', 10)
        use_selenium = config.get('use_selenium', False)
        
        logger.info(f"Scraping {url} with {'Selenium' if use_selenium else 'requests'}")
        
        # Choose scraping method
        if use_selenium:
            soup = self.scrape_with_selenium(url, timeout)
        else:
            soup = self.scrape_with_requests(url, timeout)
        
        if not soup:
            return None
        
        # Extract content based on type
        extracted_data = self._extract_content(soup, content_type, config)
        
        # Save to cache
        self._save_to_cache(cache_key, extracted_data)
        
        return extracted_data
    
    def _extract_content(self, soup: BeautifulSoup, content_type: str, config: Dict) -> Dict[str, Any]:
        """Extract relevant content from parsed HTML"""
        selectors = config.get('selectors', {})
        content_selectors = selectors.get(content_type, selectors.get('general', ['body']))
        
        extracted_content = {
            'url': '',
            'title': '',
            'content': '',
            'links': [],
            'images': [],
            'metadata': {},
            'timestamp': datetime.now().isoformat()
        }
        
        # Extract title
        title_tag = soup.find('title')
        if title_tag:
            extracted_content['title'] = title_tag.get_text().strip()
        
        # Extract main content
        content_found = False
        for selector in content_selectors:
            elements = soup.select(selector)
            if elements:
                content_texts = []
                for element in elements:
                    text = element.get_text().strip()
                    if text and len(text) > 10:  # Only meaningful content
                        content_texts.append(text)
                
                if content_texts:
                    extracted_content['content'] = ' '.join(content_texts[:5])  # Limit to first 5 items
                    content_found = True
                    break
        
        # If no specific content found, extract from body
        if not content_found:
            body = soup.find('body')
            if body:
                # Remove script and style elements
                for script in body(["script", "style"]):
                    script.decompose()
                extracted_content['content'] = body.get_text()[:1000]  # Limit content length
        
        # Extract links
        links = soup.find_all('a', href=True)
        for link in links:
            href = link.get('href')
            text = link.get_text().strip()
            if href and text:
                extracted_content['links'].append({
                    'url': href,
                    'text': text
                })
        
        # Extract images
        images = soup.find_all('img', src=True)
        for img in images:
            src = img.get('src')
            alt = img.get('alt', '')
            if src:
                extracted_content['images'].append({
                    'src': src,
                    'alt': alt
                })
        
        # Extract metadata
        meta_tags = soup.find_all('meta')
        for meta in meta_tags:
            name = meta.get('name') or meta.get('property')
            content = meta.get('content')
            if name and content:
                extracted_content['metadata'][name] = content
        
        return extracted_content
    
    def scrape_college_news(self, base_url: str = "https://tkrcet.ac.in") -> List[Dict[str, Any]]:
        """Scrape college news and announcements"""
        news_data = []
        
        try:
            # Try to find news/announcements page
            news_urls = [
                f"{base_url}/news/",
                f"{base_url}/announcements/",
                f"{base_url}/notices/",
                f"{base_url}/"
            ]
            
            for url in news_urls:
                content = self.scrape_content(url, 'news')
                if content and content.get('content'):
                    news_data.append({
                        'url': url,
                        'title': content.get('title', 'College News'),
                        'content': content.get('content', ''),
                        'timestamp': content.get('timestamp'),
                        'type': 'news'
                    })
                    break  # Found news, stop searching
            
        except Exception as e:
            logger.error(f"Error scraping college news: {e}")
        
        return news_data
    
    def scrape_exam_results(self, results_url: str) -> List[Dict[str, Any]]:
        """Scrape exam results from results portal"""
        results_data = []
        
        try:
            content = self.scrape_content(results_url, 'results')
            if content:
                results_data.append({
                    'url': results_url,
                    'title': content.get('title', 'Exam Results'),
                    'content': content.get('content', ''),
                    'timestamp': content.get('timestamp'),
                    'type': 'results'
                })
        
        except Exception as e:
            logger.error(f"Error scraping exam results: {e}")
        
        return results_data
    
    def scrape_events(self, events_url: str = "https://tkrcet.ac.in/events/") -> List[Dict[str, Any]]:
        """Scrape college events and activities"""
        events_data = []
        
        try:
            content = self.scrape_content(events_url, 'events')
            if content:
                events_data.append({
                    'url': events_url,
                    'title': content.get('title', 'College Events'),
                    'content': content.get('content', ''),
                    'timestamp': content.get('timestamp'),
                    'type': 'events'
                })
        
        except Exception as e:
            logger.error(f"Error scraping events: {e}")
        
        return events_data
    
    def scrape_links_from_page(self, url: str) -> List[Dict[str, str]]:
        """Extract all relevant links from a page"""
        try:
            content = self.scrape_content(url, 'general')
            if content:
                return content.get('links', [])
        except Exception as e:
            logger.error(f"Error scraping links from page: {e}")
        
        return []
    
    def get_page_summary(self, url: str) -> Optional[Dict[str, Any]]:
        """Get a summary of a webpage"""
        try:
            content = self.scrape_content(url, 'general')
            if content:
                return {
                    'url': url,
                    'title': content.get('title', ''),
                    'summary': content.get('content', '')[:500] + '...' if len(content.get('content', '')) > 500 else content.get('content', ''),
                    'links_count': len(content.get('links', [])),
                    'images_count': len(content.get('images', [])),
                    'timestamp': content.get('timestamp')
                }
        except Exception as e:
            logger.error(f"Error getting page summary: {e}")
        
        return None
    
    def cleanup(self):
        """Clean up resources"""
        if self.driver:
            try:
                self.driver.quit()
                logger.info("Selenium driver closed")
            except Exception as e:
                logger.error(f"Error closing Selenium driver: {e}")
    
    def __del__(self):
        """Destructor to ensure cleanup"""
        self.cleanup()

# Global instance
web_scraping_service = WebScrapingService()
