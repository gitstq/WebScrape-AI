"""
Content extractors for WebScrape-AI
"""

import re
from typing import List, Optional, Dict, Any
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup, Tag

from .models import Link, Image, Table


class ContentExtractor:
    """Extract various content elements from HTML"""
    
    def extract_links(self, html: str, base_url: str) -> List[Link]:
        """Extract all links from HTML content"""
        soup = BeautifulSoup(html, 'lxml')
        links = []
        
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            full_url = urljoin(base_url, href)
            
            # Skip anchors and javascript
            if href.startswith('#') or href.startswith('javascript:'):
                continue
                
            is_external = urlparse(full_url).netloc != urlparse(base_url).netloc
            
            links.append(Link(
                url=full_url,
                text=self._get_text(a_tag),
                title=a_tag.get('title'),
                is_external=is_external
            ))
        
        return links
    
    def extract_images(self, html: str, base_url: str) -> List[Image]:
        """Extract all images from HTML content"""
        soup = BeautifulSoup(html, 'lxml')
        images = []
        
        for img_tag in soup.find_all('img'):
            src = img_tag.get('src') or img_tag.get('data-src')
            if src:
                full_url = urljoin(base_url, src)
                images.append(Image(
                    url=full_url,
                    alt=img_tag.get('alt'),
                    title=img_tag.get('title'),
                    width=self._parse_int(img_tag.get('width')),
                    height=self._parse_int(img_tag.get('height'))
                ))
        
        return images
    
    def _get_text(self, tag: Tag) -> str:
        """Get clean text from a tag"""
        return ' '.join(tag.get_text(strip=True).split())
    
    def _parse_int(self, value: Any) -> Optional[int]:
        """Safely parse integer value"""
        if value is None:
            return None
        try:
            return int(value)
        except (ValueError, TypeError):
            return None


class ArticleExtractor:
    """Extract main article content from HTML using multiple strategies"""
    
    def __init__(self):
        self.content_selectors = [
            # Common article containers
            'article',
            '[role="main"]',
            'main',
            '.post-content',
            '.entry-content',
            '.article-content',
            '.content',
            '#content',
            '.post',
            '.entry',
            # WordPress
            '.post-body',
            '.post-inner',
            # Medium
            '.story-content',
            # Generic
            '[itemprop="articleBody"]',
            '.markdown-body',
            '.readme',
        ]
        
        self.remove_selectors = [
            'nav', 'header', 'footer', 'aside',
            '.nav', '.navigation', '.menu',
            '.sidebar', '.widget',
            '.ad', '.ads', '.advertisement',
            '.comments', '#comments',
            '.social-share', '.share-buttons',
            'script', 'style', 'noscript',
            '.cookie-banner', '.gdpr',
        ]
    
    def extract(self, html: str, url: str) -> str:
        """Extract main article content from HTML"""
        soup = BeautifulSoup(html, 'lxml')
        
        # Try readability-lxml first for better extraction
        try:
            from readability import Document
            doc = Document(html)
            return doc.summary()
        except ImportError:
            pass
        
        # Try trafilatura as fallback
        try:
            import trafilatura
            extracted = trafilatura.extract(html, include_comments=False, include_tables=True)
            if extracted:
                return f"<div>{extracted}</div>"
        except ImportError:
            pass
        
        # Fallback to custom extraction
        return self._extract_fallback(soup)
    
    def _extract_fallback(self, soup: BeautifulSoup) -> str:
        """Fallback extraction using common selectors"""
        # Remove unwanted elements
        for selector in self.remove_selectors:
            for element in soup.select(selector):
                element.decompose()
        
        # Try to find main content
        for selector in self.content_selectors:
            content = soup.select_one(selector)
            if content:
                return str(content)
        
        # Fallback to body
        body = soup.find('body')
        if body:
            return str(body)
        
        return str(soup)


class TableExtractor:
    """Extract tables from HTML content"""
    
    def extract_tables(self, html: str) -> List[Table]:
        """Extract all tables from HTML"""
        soup = BeautifulSoup(html, 'lxml')
        tables = []
        
        for table_tag in soup.find_all('table'):
            table_data = self._parse_table(table_tag)
            if table_data:
                tables.append(table_data)
        
        return tables
    
    def _parse_table(self, table_tag: Tag) -> Optional[Table]:
        """Parse a single table element"""
        # Extract caption
        caption = None
        caption_tag = table_tag.find('caption')
        if caption_tag:
            caption = caption_tag.get_text(strip=True)
        
        # Extract headers
        headers = []
        thead = table_tag.find('thead')
        if thead:
            header_row = thead.find('tr')
            if header_row:
                headers = [th.get_text(strip=True) for th in header_row.find_all(['th', 'td'])]
        
        # If no thead, try first row
        if not headers:
            first_row = table_tag.find('tr')
            if first_row:
                headers = [th.get_text(strip=True) for th in first_row.find_all('th')]
        
        # Extract rows
        rows = []
        tbody = table_tag.find('tbody') or table_tag
        
        for row in tbody.find_all('tr'):
            # Skip header row if we already got headers from thead
            if thead and row.find_parent('thead'):
                continue
                
            cells = row.find_all(['td', 'th'])
            if cells:
                row_data = [cell.get_text(strip=True) for cell in cells]
                if any(row_data):  # Skip empty rows
                    rows.append(row_data)
        
        # Only return if we have actual data
        if rows or headers:
            return Table(
                headers=headers,
                rows=rows,
                caption=caption
            )
        
        return None


class CodeExtractor:
    """Extract code blocks from HTML content"""
    
    def extract_code_blocks(self, html: str) -> List[Dict[str, Any]]:
        """Extract code blocks from HTML"""
        soup = BeautifulSoup(html, 'lxml')
        code_blocks = []
        
        # Common code selectors
        selectors = [
            'pre code',
            'pre',
            '.highlight',
            '.code-block',
            '[class*="language-"]',
            '[class*="lang-"]',
        ]
        
        for selector in selectors:
            for code_tag in soup.select(selector):
                language = self._detect_language(code_tag)
                code_text = code_tag.get_text()
                
                code_blocks.append({
                    'language': language,
                    'code': code_text,
                    'html': str(code_tag)
                })
        
        return code_blocks
    
    def _detect_language(self, code_tag: Tag) -> Optional[str]:
        """Detect programming language from class names"""
        classes = code_tag.get('class', [])
        if isinstance(classes, str):
            classes = classes.split()
        
        for cls in classes:
            if cls.startswith('language-'):
                return cls.replace('language-', '')
            if cls.startswith('lang-'):
                return cls.replace('lang-', '')
        
        # Check parent pre tag
        parent = code_tag.find_parent('pre')
        if parent:
            parent_classes = parent.get('class', [])
            if isinstance(parent_classes, str):
                parent_classes = parent_classes.split()
            for cls in parent_classes:
                if cls.startswith('language-'):
                    return cls.replace('language-', '')
        
        return None
