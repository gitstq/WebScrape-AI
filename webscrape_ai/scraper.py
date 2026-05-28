"""
Main WebScraper implementation for WebScrape-AI
"""

import time
import requests
from urllib.parse import urljoin, urlparse
from typing import Optional, List, Dict, Any

from .models import ScrapeResult, ScrapeOptions, Metadata, Link, Image, Table, OutputFormat
from .extractors import ContentExtractor, ArticleExtractor, TableExtractor
from .converters import MarkdownConverter
from .utils import URLUtils, ContentCleaner, MetadataExtractor


class WebScraper:
    """
    Intelligent Web Content Scraper for LLMs
    
    Extracts clean, structured content from web pages and converts them
    to LLM-friendly Markdown format.
    
    Args:
        options: Default scrape options to use for all requests
        
    Example:
        >>> scraper = WebScraper()
        >>> result = scraper.scrape("https://example.com/article")
        >>> print(result.markdown)
    """
    
    DEFAULT_USER_AGENT = (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 WebScrapeAI/1.0"
    )
    
    def __init__(self, options: Optional[ScrapeOptions] = None):
        self.default_options = options or ScrapeOptions()
        self.content_extractor = ContentExtractor()
        self.article_extractor = ArticleExtractor()
        self.table_extractor = TableExtractor()
        self.markdown_converter = MarkdownConverter()
        self.metadata_extractor = MetadataExtractor()
        self.content_cleaner = ContentCleaner()
        
    def scrape(
        self, 
        url: str, 
        options: Optional[ScrapeOptions] = None
    ) -> ScrapeResult:
        """
        Scrape a single URL and extract content
        
        Args:
            url: The URL to scrape
            options: Scrape options (uses default if not provided)
            
        Returns:
            ScrapeResult containing extracted content
        """
        opts = options or self.default_options
        start_time = time.time()
        
        try:
            # Validate URL
            if not URLUtils.is_valid_url(url):
                return ScrapeResult(
                    url=url,
                    markdown="",
                    success=False,
                    error_message=f"Invalid URL: {url}",
                    duration_seconds=time.time() - start_time
                )
            
            # Fetch the page
            response = self._fetch(url, opts)
            
            # Extract content
            result = self._process_response(response, url, opts)
            result.duration_seconds = time.time() - start_time
            
            return result
            
        except requests.exceptions.RequestException as e:
            return ScrapeResult(
                url=url,
                markdown="",
                success=False,
                error_message=f"Request failed: {str(e)}",
                duration_seconds=time.time() - start_time
            )
        except Exception as e:
            return ScrapeResult(
                url=url,
                markdown="",
                success=False,
                error_message=f"Scraping failed: {str(e)}",
                duration_seconds=time.time() - start_time
            )
    
    def scrape_multiple(
        self, 
        urls: List[str], 
        options: Optional[ScrapeOptions] = None
    ) -> List[ScrapeResult]:
        """
        Scrape multiple URLs sequentially
        
        Args:
            urls: List of URLs to scrape
            options: Scrape options
            
        Returns:
            List of ScrapeResult objects
        """
        results = []
        for url in urls:
            result = self.scrape(url, options)
            results.append(result)
        return results
    
    def _fetch(self, url: str, options: ScrapeOptions) -> requests.Response:
        """Fetch the URL with proper headers and options"""
        headers = {
            "User-Agent": options.user_agent or self.DEFAULT_USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.5",
            "Accept-Encoding": "gzip, deflate, br",
            "DNT": "1",
            "Connection": "keep-alive",
            "Upgrade-Insecure-Requests": "1",
            "Sec-Fetch-Dest": "document",
            "Sec-Fetch-Mode": "navigate",
            "Sec-Fetch-Site": "none",
            "Sec-Fetch-User": "?1",
            "Cache-Control": "max-age=0",
        }
        
        # Merge custom headers
        if options.headers:
            headers.update(options.headers)
        
        request_kwargs = {
            "headers": headers,
            "timeout": options.timeout,
            "allow_redirects": options.follow_redirects,
            "verify": options.verify_ssl,
        }
        
        if options.cookies:
            request_kwargs["cookies"] = options.cookies
            
        if options.proxy:
            request_kwargs["proxies"] = {"http": options.proxy, "https": options.proxy}
        
        response = requests.get(url, **request_kwargs)
        response.raise_for_status()
        
        # Check content length
        content_length = len(response.content)
        if content_length > options.max_content_length:
            raise ValueError(f"Content too large: {content_length} bytes (max: {options.max_content_length})")
        
        return response
    
    def _process_response(
        self, 
        response: requests.Response, 
        url: str, 
        options: ScrapeOptions
    ) -> ScrapeResult:
        """Process the HTTP response and extract content"""
        
        html_content = response.text
        encoding = response.encoding or "utf-8"
        
        # Extract metadata
        metadata = self.metadata_extractor.extract(html_content, url) if options.extract_metadata else Metadata()
        
        # Extract main content
        main_content = self.article_extractor.extract(html_content, url)
        
        # Clean content if requested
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
            html=main_content if options.output_format == OutputFormat.HTML else None,
            text=text,
            metadata=metadata,
            links=links,
            images=images,
            tables=tables,
            status_code=response.status_code,
            content_type_header=response.headers.get("Content-Type"),
            encoding=encoding,
            success=True
        )
