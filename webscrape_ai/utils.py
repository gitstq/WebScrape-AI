"""
Utility functions for WebScrape-AI
"""

import re
from typing import Optional, Dict, List, Any
from urllib.parse import urlparse, urljoin
from datetime import datetime

from bs4 import BeautifulSoup


class URLUtils:
    """URL utility functions"""
    
    @staticmethod
    def is_valid_url(url: str) -> bool:
        """Check if a URL is valid"""
        if not url:
            return False
        
        try:
            result = urlparse(url)
            return all([result.scheme in ['http', 'https'], result.netloc])
        except Exception:
            return False
    
    @staticmethod
    def normalize_url(url: str) -> str:
        """Normalize a URL"""
        parsed = urlparse(url)
        # Remove default ports
        netloc = parsed.netloc
        if ':80' in netloc and parsed.scheme == 'http':
            netloc = netloc.replace(':80', '')
        if ':443' in netloc and parsed.scheme == 'https':
            netloc = netloc.replace(':443', '')
        
        # Reconstruct URL
        return f"{parsed.scheme}://{netloc}{parsed.path}"
    
    @staticmethod
    def get_domain(url: str) -> str:
        """Extract domain from URL"""
        parsed = urlparse(url)
        return parsed.netloc
    
    @staticmethod
    def is_external_link(base_url: str, link_url: str) -> bool:
        """Check if a link is external"""
        base_domain = URLUtils.get_domain(base_url)
        link_domain = URLUtils.get_domain(link_url)
        return base_domain != link_domain


class ContentCleaner:
    """Clean and normalize content"""
    
    @staticmethod
    def clean_whitespace(text: str) -> str:
        """Clean up excessive whitespace"""
        # Replace multiple spaces with single space
        text = re.sub(r' +', ' ', text)
        # Replace multiple newlines with max 2
        text = re.sub(r'\n{3,}', '\n\n', text)
        # Remove leading/trailing whitespace from lines
        lines = [line.strip() for line in text.split('\n')]
        return '\n'.join(lines)
    
    @staticmethod
    def html_to_text(html: str) -> str:
        """Convert HTML to plain text"""
        soup = BeautifulSoup(html, 'lxml')
        
        # Remove script and style elements
        for script in soup.find_all(['script', 'style', 'noscript']):
            script.decompose()
        
        # Get text
        text = soup.get_text(separator='\n')
        
        # Clean up
        lines = [line.strip() for line in text.split('\n')]
        lines = [line for line in lines if line]
        
        return '\n'.join(lines)
    
    @staticmethod
    def remove_html_tags(html: str) -> str:
        """Remove all HTML tags"""
        soup = BeautifulSoup(html, 'lxml')
        return soup.get_text()
    
    @staticmethod
    def truncate_text(text: str, max_length: int, suffix: str = "...") -> str:
        """Truncate text to maximum length"""
        if len(text) <= max_length:
            return text
        return text[:max_length - len(suffix)] + suffix


class MetadataExtractor:
    """Extract metadata from HTML content"""
    
    def extract(self, html: str, url: str) -> 'Metadata':
        """Extract all metadata from HTML"""
        from .models import Metadata
        
        soup = BeautifulSoup(html, 'lxml')
        
        metadata = Metadata()
        
        # Basic metadata
        metadata.title = self._extract_title(soup)
        metadata.description = self._extract_meta(soup, 'description')
        metadata.author = self._extract_meta(soup, 'author')
        metadata.keywords = self._extract_keywords(soup)
        metadata.language = self._extract_language(soup)
        metadata.canonical_url = self._extract_canonical(soup, url)
        
        # Dates
        metadata.published_date = self._extract_date(soup, 'published')
        metadata.modified_date = self._extract_date(soup, 'modified')
        
        # Open Graph tags
        metadata.og_tags = self._extract_og_tags(soup)
        
        # Twitter tags
        metadata.twitter_tags = self._extract_twitter_tags(soup)
        
        return metadata
    
    def _extract_title(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract page title"""
        # Try OG title first
        og_title = soup.find('meta', property='og:title')
        if og_title:
            return og_title.get('content')
        
        # Try Twitter title
        twitter_title = soup.find('meta', attrs={'name': 'twitter:title'})
        if twitter_title:
            return twitter_title.get('content')
        
        # Fallback to title tag
        title_tag = soup.find('title')
        if title_tag:
            return title_tag.get_text(strip=True)
        
        # Try h1
        h1 = soup.find('h1')
        if h1:
            return h1.get_text(strip=True)
        
        return None
    
    def _extract_meta(self, soup: BeautifulSoup, name: str) -> Optional[str]:
        """Extract meta tag content"""
        # Try name attribute
        meta = soup.find('meta', attrs={'name': name})
        if meta:
            return meta.get('content')
        
        # Try property attribute (for OG tags)
        meta = soup.find('meta', property=f'og:{name}')
        if meta:
            return meta.get('content')
        
        return None
    
    def _extract_keywords(self, soup: BeautifulSoup) -> List[str]:
        """Extract keywords"""
        keywords_str = self._extract_meta(soup, 'keywords')
        if keywords_str:
            return [k.strip() for k in keywords_str.split(',')]
        return []
    
    def _extract_language(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract page language"""
        html_tag = soup.find('html')
        if html_tag and html_tag.get('lang'):
            return html_tag.get('lang')
        
        # Try content-language meta
        meta = soup.find('meta', attrs={'http-equiv': 'content-language'})
        if meta:
            return meta.get('content')
        
        return None
    
    def _extract_canonical(self, soup: BeautifulSoup, default_url: str) -> str:
        """Extract canonical URL"""
        canonical = soup.find('link', attrs={'rel': 'canonical'})
        if canonical:
            return canonical.get('href', default_url)
        return default_url
    
    def _extract_date(self, soup: BeautifulSoup, date_type: str) -> Optional[datetime]:
        """Extract date from meta tags"""
        date_str = None
        
        if date_type == 'published':
            date_str = (
                self._extract_meta(soup, 'article:published_time') or
                self._extract_meta(soup, 'published_time') or
                self._extract_meta(soup, 'datePublished')
            )
        elif date_type == 'modified':
            date_str = (
                self._extract_meta(soup, 'article:modified_time') or
                self._extract_meta(soup, 'modified_time') or
                self._extract_meta(soup, 'dateModified')
            )
        
        if date_str:
            try:
                # Try ISO format
                return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            except ValueError:
                try:
                    # Try common formats
                    for fmt in ['%Y-%m-%d', '%Y-%m-%d %H:%M:%S', '%d/%m/%Y']:
                        try:
                            return datetime.strptime(date_str, fmt)
                        except ValueError:
                            continue
                except Exception:
                    pass
        
        return None
    
    def _extract_og_tags(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract Open Graph tags"""
        og_tags = {}
        for tag in soup.find_all('meta', property=lambda x: x and x.startswith('og:')):
            prop = tag.get('property', '').replace('og:', '')
            content = tag.get('content', '')
            if prop and content:
                og_tags[prop] = content
        return og_tags
    
    def _extract_twitter_tags(self, soup: BeautifulSoup) -> Dict[str, str]:
        """Extract Twitter Card tags"""
        twitter_tags = {}
        for tag in soup.find_all('meta', attrs={'name': lambda x: x and x.startswith('twitter:')}):
            name = tag.get('name', '').replace('twitter:', '')
            content = tag.get('content', '')
            if name and content:
                twitter_tags[name] = content
        return twitter_tags


class RateLimiter:
    """Simple rate limiter for web requests"""
    
    def __init__(self, requests_per_second: float = 1.0):
        self.requests_per_second = requests_per_second
        self.min_interval = 1.0 / requests_per_second
        self.last_request_time = 0
    
    def wait(self):
        """Wait if necessary to respect rate limit"""
        import time
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.min_interval:
            time.sleep(self.min_interval - time_since_last)
        
        self.last_request_time = time.time()
