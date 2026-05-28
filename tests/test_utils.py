"""
Tests for the utils module
"""

import pytest
from datetime import datetime

from webscrape_ai.utils import URLUtils, ContentCleaner, MetadataExtractor
from webscrape_ai.models import Metadata


class TestURLUtils:
    """Test cases for URLUtils"""
    
    def test_is_valid_url_http(self):
        """Test valid HTTP URL"""
        assert URLUtils.is_valid_url("http://example.com") is True
    
    def test_is_valid_url_https(self):
        """Test valid HTTPS URL"""
        assert URLUtils.is_valid_url("https://example.com") is True
    
    def test_is_valid_url_invalid(self):
        """Test invalid URLs"""
        assert URLUtils.is_valid_url("not-a-url") is False
        assert URLUtils.is_valid_url("") is False
        assert URLUtils.is_valid_url("ftp://example.com") is False
    
    def test_get_domain(self):
        """Test domain extraction"""
        assert URLUtils.get_domain("https://example.com/path") == "example.com"
        assert URLUtils.get_domain("http://sub.example.com") == "sub.example.com"
    
    def test_is_external_link(self):
        """Test external link detection"""
        assert URLUtils.is_external_link(
            "https://example.com", 
            "https://other.com"
        ) is True
        
        assert URLUtils.is_external_link(
            "https://example.com", 
            "https://example.com/page"
        ) is False


class TestContentCleaner:
    """Test cases for ContentCleaner"""
    
    def test_clean_whitespace(self):
        """Test whitespace cleaning"""
        text = "Line 1\n\n\n\nLine 2"
        result = ContentCleaner.clean_whitespace(text)
        assert "\n\n\n" not in result
    
    def test_html_to_text(self):
        """Test HTML to text conversion"""
        html = "<p>Hello</p><script>alert('test')</script><p>World</p>"
        result = ContentCleaner.html_to_text(html)
        
        assert "Hello" in result
        assert "World" in result
        assert "alert" not in result
    
    def test_remove_html_tags(self):
        """Test HTML tag removal"""
        html = "<p>Text with <b>bold</b> and <i>italic</i></p>"
        result = ContentCleaner.remove_html_tags(html)
        
        assert "<p>" not in result
        assert "<b>" not in result
        assert "Text with" in result
        assert "bold" in result
    
    def test_truncate_text(self):
        """Test text truncation"""
        text = "This is a long text that needs truncation"
        result = ContentCleaner.truncate_text(text, 20)
        
        assert len(result) <= 20
        assert result.endswith("...")


class TestMetadataExtractor:
    """Test cases for MetadataExtractor"""
    
    def test_extract_title_from_title_tag(self):
        """Test title extraction from title tag"""
        html = "<html><head><title>Page Title</title></head><body></body></html>"
        extractor = MetadataExtractor()
        
        metadata = extractor.extract(html, "https://example.com")
        
        assert metadata.title == "Page Title"
    
    def test_extract_title_from_og_tag(self):
        """Test title extraction from Open Graph tag"""
        html = """
        <html>
            <head>
                <meta property="og:title" content="OG Title">
                <title>Page Title</title>
            </head>
        </html>
        """
        extractor = MetadataExtractor()
        
        metadata = extractor.extract(html, "https://example.com")
        
        assert metadata.title == "OG Title"
    
    def test_extract_description(self):
        """Test description extraction"""
        html = """
        <html>
            <head>
                <meta name="description" content="Page description here">
            </head>
        </html>
        """
        extractor = MetadataExtractor()
        
        metadata = extractor.extract(html, "https://example.com")
        
        assert metadata.description == "Page description here"
    
    def test_extract_keywords(self):
        """Test keywords extraction"""
        html = """
        <html>
            <head>
                <meta name="keywords" content="python, web, scraping">
            </head>
        </html>
        """
        extractor = MetadataExtractor()
        
        metadata = extractor.extract(html, "https://example.com")
        
        assert "python" in metadata.keywords
        assert "web" in metadata.keywords
        assert "scraping" in metadata.keywords
    
    def test_extract_og_tags(self):
        """Test Open Graph tags extraction"""
        html = """
        <html>
            <head>
                <meta property="og:title" content="Title">
                <meta property="og:description" content="Description">
                <meta property="og:image" content="https://example.com/image.jpg">
            </head>
        </html>
        """
        extractor = MetadataExtractor()
        
        metadata = extractor.extract(html, "https://example.com")
        
        assert metadata.og_tags.get('title') == "Title"
        assert metadata.og_tags.get('description') == "Description"
        assert metadata.og_tags.get('image') == "https://example.com/image.jpg"
    
    def test_extract_twitter_tags(self):
        """Test Twitter Card tags extraction"""
        html = """
        <html>
            <head>
                <meta name="twitter:title" content="Twitter Title">
                <meta name="twitter:card" content="summary">
            </head>
        </html>
        """
        extractor = MetadataExtractor()
        
        metadata = extractor.extract(html, "https://example.com")
        
        assert metadata.twitter_tags.get('title') == "Twitter Title"
        assert metadata.twitter_tags.get('card') == "summary"
