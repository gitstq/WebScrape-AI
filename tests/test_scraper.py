"""
Tests for the WebScraper class
"""

import pytest
from unittest.mock import Mock, patch, MagicMock

from webscrape_ai.scraper import WebScraper
from webscrape_ai.models import ScrapeOptions, ScrapeResult, OutputFormat


class TestWebScraper:
    """Test cases for WebScraper"""
    
    def test_init_default_options(self):
        """Test scraper initialization with default options"""
        scraper = WebScraper()
        assert scraper.default_options is not None
        assert scraper.default_options.output_format == OutputFormat.MARKDOWN
    
    def test_init_custom_options(self):
        """Test scraper initialization with custom options"""
        options = ScrapeOptions(timeout=60, include_images=False)
        scraper = WebScraper(options)
        assert scraper.default_options.timeout == 60
        assert scraper.default_options.include_images is False
    
    @patch('webscrape_ai.scraper.requests.get')
    def test_scrape_success(self, mock_get):
        """Test successful scraping"""
        # Mock response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = '<html><head><title>Test</title></head><body><h1>Hello</h1></body></html>'
        mock_response.encoding = 'utf-8'
        mock_response.headers = {'Content-Type': 'text/html'}
        mock_response.content = mock_response.text.encode()
        mock_get.return_value = mock_response
        
        scraper = WebScraper()
        result = scraper.scrape("https://example.com")
        
        assert result.success is True
        assert result.status_code == 200
        assert result.url == "https://example.com"
    
    def test_scrape_invalid_url(self):
        """Test scraping with invalid URL"""
        scraper = WebScraper()
        result = scraper.scrape("not-a-valid-url")
        
        assert result.success is False
        assert "Invalid URL" in result.error_message
    
    @patch('webscrape_ai.scraper.requests.get')
    def test_scrape_request_exception(self, mock_get):
        """Test handling of request exceptions"""
        import requests
        mock_get.side_effect = requests.exceptions.ConnectionError("Connection failed")
        
        scraper = WebScraper()
        result = scraper.scrape("https://example.com")
        
        assert result.success is False
        assert "Request failed" in result.error_message
    
    def test_scrape_multiple(self):
        """Test scraping multiple URLs"""
        scraper = WebScraper()
        
        with patch.object(scraper, 'scrape') as mock_scrape:
            mock_scrape.return_value = ScrapeResult(
                url="https://example.com",
                markdown="Test content",
                success=True
            )
            
            urls = ["https://example1.com", "https://example2.com"]
            results = scraper.scrape_multiple(urls)
            
            assert len(results) == 2
            assert mock_scrape.call_count == 2


class TestScrapeOptions:
    """Test cases for ScrapeOptions"""
    
    def test_default_options(self):
        """Test default option values"""
        options = ScrapeOptions()
        
        assert options.output_format == OutputFormat.MARKDOWN
        assert options.include_images is True
        assert options.include_links is True
        assert options.include_tables is True
        assert options.extract_metadata is True
        assert options.timeout == 30
        assert options.follow_redirects is True
    
    def test_custom_options(self):
        """Test custom option values"""
        options = ScrapeOptions(
            output_format=OutputFormat.TEXT,
            include_images=False,
            timeout=60
        )
        
        assert options.output_format == OutputFormat.TEXT
        assert options.include_images is False
        assert options.timeout == 60


class TestScrapeResult:
    """Test cases for ScrapeResult"""
    
    def test_to_dict(self):
        """Test conversion to dictionary"""
        from webscrape_ai.models import Metadata
        
        result = ScrapeResult(
            url="https://example.com",
            markdown="# Test",
            metadata=Metadata(title="Test Page"),
            success=True
        )
        
        data = result.to_dict()
        
        assert data['url'] == "https://example.com"
        assert data['markdown'] == "# Test"
        assert data['success'] is True
        assert data['metadata']['title'] == "Test Page"
