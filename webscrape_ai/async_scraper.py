"""
Async WebScraper implementation for WebScrape-AI
"""

import asyncio
import aiohttp
import aiofiles
from typing import Optional, List, Dict, Any
from urllib.parse import urljoin, urlparse
from datetime import datetime

from .models import ScrapeResult, ScrapeOptions, Metadata, Link, Image, Table
from .extractors import ContentExtractor, ArticleExtractor, TableExtractor
from .converters import MarkdownConverter
from .utils import URLUtils, ContentCleaner, MetadataExtractor


class AsyncWebScraper:
    """
    Asynchronous Web Content Scraper for high-performance batch processing
    
    Example:
        >>> scraper = AsyncWebScraper()
        >>> results = await scraper.scrape_multiple(["https://example.com", "https://example.org"])
    """
    
    DEFAULT_USER_AGENT = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 WebScrapeAI/1.0"
    )
    
    def __init__(
        self, 
        options: Optional[ScrapeOptions] = None,
        max_concurrent: int = 5,
        requests_per_second: float = 2.0
    ):
        self.default_options = options or ScrapeOptions()
        self.max_concurrent = max_concurrent
        self.requests_per_second = requests_per_second
        
        self.content_extractor = ContentExtractor()
        self.article_extractor = ArticleExtractor()
        self.table_extractor = TableExtractor()
        self.markdown_converter = MarkdownConverter()
        self.metadata_extractor = MetadataExtractor()
        self.content_cleaner = ContentCleaner()
        
        self._semaphore = None
        self._session: Optional[aiohttp.ClientSession] = None
    
    async def __aenter__(self):
        """Async context manager entry"""
        self._semaphore = asyncio.Semaphore(self.max_concurrent)
        connector = aiohttp.TCPConnector(limit=100, limit_per_host=10)
        timeout = aiohttp.ClientTimeout(total=30)
        self._session = aiohttp.ClientSession(
            connector=connector,
            timeout=timeout
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self._session:
            await self._session.close()
            self._session = None
    
    async def scrape(
        self, 
        url: str, 
        options: Optional[ScrapeOptions] = None
    ) -> ScrapeResult:
        """
        Scrape a single URL asynchronously
        
        Args:
            url: The URL to scrape
            options: Scrape options
            
        Returns:
            ScrapeResult containing extracted content
        """
        opts = options or self.default_options
        start_time = asyncio.get_event_loop().time()
        
        if not URLUtils.is_valid_url(url):
            return ScrapeResult(
                url=url,
                markdown="",
                success=False,
                error_message=f"Invalid URL: {url}",
                duration_seconds=asyncio.get_event_loop().time() - start_time
            )
        
        try:
            if self._session is None:
                # Create temporary session if not in context manager
                async with self:
                    return await self._scrape_with_session(url, opts, start_time)
            else:
                return await self._scrape_with_session(url, opts, start_time)
                
        except Exception as e:
            return ScrapeResult(
                url=url,
                markdown="",
                success=False,
                error_message=f"Scraping failed: {str(e)}",
                duration_seconds=asyncio.get_event_loop().time() - start_time
            )
    
    async def _scrape_with_session(
        self, 
        url: str, 
        options: ScrapeOptions,
        start_time: float
    ) -> ScrapeResult:
        """Scrape using the current session"""
        async with self._semaphore:
            # Rate limiting
            await asyncio.sleep(1.0 / self.requests_per_second)
            
            try:
                response = await self._fetch(url, options)
                result = await self._process_response(response, url, options)
                result.duration_seconds = asyncio.get_event_loop().time() - start_time
                return result
                
            except aiohttp.ClientError as e:
                return ScrapeResult(
                    url=url,
                    markdown="",
                    success=False,
                    error_message=f"Request failed: {str(e)}",
                    duration_seconds=asyncio.get_event_loop().time() - start_time
                )
    
    async def scrape_multiple(
        self, 
        urls: List[str], 
        options: Optional[ScrapeOptions] = None
    ) -> List[ScrapeResult]:
        """
        Scrape multiple URLs concurrently
        
        Args:
            urls: List of URLs to scrape
            options: Scrape options
            
        Returns:
            List of ScrapeResult objects
        """
        tasks = [self.scrape(url, options) for url in urls]
        return await asyncio.gather(*tasks)
    
    async def _fetch(self, url: str, options: ScrapeOptions) -> aiohttp.ClientResponse:
        """Fetch URL asynchronously"""
        headers = {
            "User-Agent": options.user_agent or self.DEFAULT_USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Accept-Encoding": "gzip, deflate",
            "DNT": "1",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
        }
        
        if options.headers:
            headers.update(options.headers)
        
        request_kwargs = {
            "headers": headers,
            "allow_redirects": options.follow_redirects,
            "ssl": options.verify_ssl,
        }
        
        if options.cookies:
            request_kwargs["cookies"] = options.cookies
        
        if options.proxy:
            request_kwargs["proxy"] = options.proxy
        
        async with self._session.get(url, **request_kwargs) as response:
            response.raise_for_status()
            return response
    
    async def _process_response(
        self, 
        response: aiohttp.ClientResponse, 
        url: str, 
        options: ScrapeOptions
    ) -> ScrapeResult:
        """Process the HTTP response"""
        html_content = await response.text()
        encoding = response.charset or "utf-8"
        
        # Check content length
        content_length = len(html_content.encode(encoding))
        if content_length > options.max_content_length:
            raise ValueError(f"Content too large: {content_length} bytes")
        
        # Extract metadata
        metadata = self.metadata_extractor.extract(html_content, url) if options.extract_metadata else Metadata()
        
        # Extract main content
        main_content = self.article_extractor.extract(html_content, url)
        
        # Clean content
        if options.clean_whitespace:
            main_content = self.content_cleaner.clean_whitespace(main_content)
        
        # Convert to markdown
        markdown = self.markdown_converter.convert(main_content, url)
        
        # Extract plain text
        text = self.content_cleaner.html_to_text(main_content)
        
        # Extract links
        links = []
        if options.include_links:
            links = self.content_extractor.extract_links(html_content, url)
        
        # Extract images
        images = []
        if options.include_images:
            images = self.content_extractor.extract_images(html_content, url)
        
        # Extract tables
        tables = []
        if options.include_tables:
            tables = self.table_extractor.extract_tables(html_content)
        
        return ScrapeResult(
            url=url,
            markdown=markdown,
            text=text,
            metadata=metadata,
            links=links,
            images=images,
            tables=tables,
            status_code=response.status,
            content_type_header=response.headers.get("Content-Type"),
            encoding=encoding,
            success=True
        )
