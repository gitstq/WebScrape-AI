"""
Data models for WebScrape-AI
"""

from dataclasses import dataclass, field
from typing import Optional, Dict, List, Any, Union
from datetime import datetime
from enum import Enum


class OutputFormat(Enum):
    """Supported output formats"""
    MARKDOWN = "markdown"
    HTML = "html"
    TEXT = "text"
    JSON = "json"


class ContentType(Enum):
    """Types of content that can be extracted"""
    ARTICLE = "article"
    PRODUCT = "product"
    DOCUMENTATION = "documentation"
    BLOG = "blog"
    FORUM = "forum"
    GENERIC = "generic"


@dataclass
class Link:
    """Represents a link found in the content"""
    url: str
    text: str
    title: Optional[str] = None
    is_external: bool = False


@dataclass
class Image:
    """Represents an image found in the content"""
    url: str
    alt: Optional[str] = None
    title: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None


@dataclass
class Table:
    """Represents a table extracted from the content"""
    headers: List[str]
    rows: List[List[str]]
    caption: Optional[str] = None


@dataclass
class Metadata:
    """Page metadata"""
    title: Optional[str] = None
    description: Optional[str] = None
    author: Optional[str] = None
    published_date: Optional[datetime] = None
    modified_date: Optional[datetime] = None
    keywords: List[str] = field(default_factory=list)
    language: Optional[str] = None
    canonical_url: Optional[str] = None
    og_tags: Dict[str, str] = field(default_factory=dict)
    twitter_tags: Dict[str, str] = field(default_factory=dict)


@dataclass
class ScrapeOptions:
    """Options for scraping a webpage"""
    output_format: OutputFormat = OutputFormat.MARKDOWN
    content_type: ContentType = ContentType.GENERIC
    include_images: bool = True
    include_links: bool = True
    include_tables: bool = True
    extract_metadata: bool = True
    remove_ads: bool = True
    remove_navigation: bool = True
    remove_footer: bool = True
    clean_whitespace: bool = True
    user_agent: Optional[str] = None
    timeout: int = 30
    follow_redirects: bool = True
    verify_ssl: bool = True
    headers: Optional[Dict[str, str]] = None
    cookies: Optional[Dict[str, str]] = None
    proxy: Optional[str] = None
    max_content_length: int = 10 * 1024 * 1024  # 10MB
    wait_for_js: bool = False
    js_timeout: int = 10

    def __post_init__(self):
        if self.headers is None:
            self.headers = {}


@dataclass
class ScrapeResult:
    """Result of scraping a webpage"""
    url: str
    markdown: str
    html: Optional[str] = None
    text: Optional[str] = None
    metadata: Metadata = field(default_factory=Metadata)
    links: List[Link] = field(default_factory=list)
    images: List[Image] = field(default_factory=list)
    tables: List[Table] = field(default_factory=list)
    status_code: int = 200
    content_type_header: Optional[str] = None
    encoding: str = "utf-8"
    scrape_time: datetime = field(default_factory=datetime.now)
    duration_seconds: float = 0.0
    success: bool = True
    error_message: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert result to dictionary"""
        return {
            "url": self.url,
            "markdown": self.markdown,
            "html": self.html,
            "text": self.text,
            "metadata": {
                "title": self.metadata.title,
                "description": self.metadata.description,
                "author": self.metadata.author,
                "published_date": self.metadata.published_date.isoformat() if self.metadata.published_date else None,
                "modified_date": self.metadata.modified_date.isoformat() if self.metadata.modified_date else None,
                "keywords": self.metadata.keywords,
                "language": self.metadata.language,
                "canonical_url": self.metadata.canonical_url,
                "og_tags": self.metadata.og_tags,
                "twitter_tags": self.metadata.twitter_tags,
            },
            "links": [{"url": l.url, "text": l.text, "title": l.title, "is_external": l.is_external} for l in self.links],
            "images": [{"url": i.url, "alt": i.alt, "title": i.title} for i in self.images],
            "tables": [{"headers": t.headers, "rows": t.rows, "caption": t.caption} for t in self.tables],
            "status_code": self.status_code,
            "encoding": self.encoding,
            "scrape_time": self.scrape_time.isoformat(),
            "duration_seconds": self.duration_seconds,
            "success": self.success,
            "error_message": self.error_message,
        }
