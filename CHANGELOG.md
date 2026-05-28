# Changelog

All notable changes to WebScrape-AI will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2025-05-28

### 🎉 Initial Release

### ✨ Features

- **Core Scraping Engine**
  - Intelligent content extraction using multiple strategies
  - Automatic article detection and main content extraction
  - Support for various content types (article, blog, documentation, product)
  - Clean removal of ads, navigation, and footer elements

- **Markdown Conversion**
  - High-quality HTML to Markdown conversion
  - Preserves formatting, links, and images
  - Table extraction and conversion to Markdown format
  - Code block detection with language identification

- **Metadata Extraction**
  - Automatic extraction of page metadata (title, description, author)
  - Open Graph and Twitter Card support
  - Published and modified date detection
  - Keyword and language identification

- **Async Support**
  - High-performance async scraping for batch operations
  - Configurable concurrency and rate limiting
  - Semaphore-based request throttling

- **CLI Tool**
  - Easy-to-use command-line interface
  - Single URL and batch scraping modes
  - Multiple output formats (Markdown, JSON)
  - Rich progress indicators and verbose output

- **Developer Friendly**
  - Clean, well-documented Python API
  - Type hints throughout
  - Pydantic models for data validation
  - Comprehensive error handling

### 🔧 Technical Details

- Python 3.9+ support
- Built on top of BeautifulSoup4, html2text, and trafilatura
- Optional Playwright and Selenium support for JavaScript-heavy sites
- MIT Licensed

[1.0.0]: https://github.com/gitstq/WebScrape-AI/releases/tag/v1.0.0
