"""
WebScrape-AI: Intelligent Web Content Scraper & Markdown Converter for LLMs

A powerful, lightweight Python library for extracting clean, structured content
from web pages and converting them to LLM-friendly Markdown format.

Example:
    >>> from webscrape_ai import WebScraper
    >>> scraper = WebScraper()
    >>> result = scraper.scrape("https://example.com")
    >>> print(result.markdown)
"""

__version__ = "1.0.0"
__author__ = "WebScrape AI Team"
__email__ = "hello@webscrape-ai.dev"
__license__ = "MIT"

from .scraper import WebScraper, ScrapeResult, ScrapeOptions
from .async_scraper import AsyncWebScraper
from .extractors import ContentExtractor, ArticleExtractor, TableExtractor
from .converters import MarkdownConverter, HTMLToMarkdown
from .utils import URLUtils, ContentCleaner, MetadataExtractor

__all__ = [
    "WebScraper",
    "AsyncWebScraper",
    "ScrapeResult",
    "ScrapeOptions",
    "ContentExtractor",
    "ArticleExtractor",
    "TableExtractor",
    "MarkdownConverter",
    "HTMLToMarkdown",
    "URLUtils",
    "ContentCleaner",
    "MetadataExtractor",
]
