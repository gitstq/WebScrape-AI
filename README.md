# 🚀 WebScrape-AI

<p align="center">
  <strong>Intelligent Web Content Scraper & Markdown Converter for LLMs</strong>
</p>

<p align="center">
  <a href="README.zh-CN.md">简体中文</a> |
  <a href="README.zh-TW.md">繁體中文</a> |
  <a href="README.md">English</a>
</p>

<p align="center">
  <a href="https://github.com/gitstq/WebScrape-AI/releases">
    <img src="https://img.shields.io/github/v/release/gitstq/WebScrape-AI?color=blue" alt="Release">
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/github/license/gitstq/WebScrape-AI?color=green" alt="License">
  </a>
  <a href="https://www.python.org/downloads/">
    <img src="https://img.shields.io/badge/python-3.9+-blue.svg" alt="Python">
  </a>
  <a href="https://github.com/gitstq/WebScrape-AI/stargazers">
    <img src="https://img.shields.io/github/stars/gitstq/WebScrape-AI?style=social" alt="Stars">
  </a>
</p>

---

## 🎉 What is WebScrape-AI?

**WebScrape-AI** is a powerful, lightweight Python library designed to extract clean, structured content from web pages and convert them to **LLM-friendly Markdown format**. Whether you're building AI applications, training language models, or simply need to process web content programmatically, WebScrape-AI makes it effortless.

### 💡 Why WebScrape-AI?

- **🤖 LLM-Optimized**: Output is specifically formatted for Large Language Models
- **⚡ High Performance**: Async support for batch processing thousands of URLs
- **🎯 Intelligent Extraction**: Automatically detects and extracts main content, removing ads and clutter
- **📊 Rich Metadata**: Extracts Open Graph, Twitter Cards, and page metadata
- **🔧 Developer Friendly**: Clean API with comprehensive type hints

---

## ✨ Core Features

| Feature | Description | Status |
|---------|-------------|--------|
| 📝 **Smart Markdown Conversion** | High-quality HTML to Markdown with preserved formatting | ✅ |
| 🧠 **AI Content Extraction** | Intelligent article detection using multiple strategies | ✅ |
| 📋 **Table Extraction** | Convert HTML tables to Markdown format | ✅ |
| 🖼️ **Image & Link Detection** | Extract all media and references | ✅ |
| 📊 **Metadata Extraction** | OG tags, Twitter Cards, published dates | ✅ |
| ⚡ **Async Batch Processing** | Scrape multiple URLs concurrently | ✅ |
| 🖥️ **Beautiful CLI** | Rich terminal interface with progress indicators | ✅ |
| 🔒 **Rate Limiting** | Built-in request throttling | ✅ |

---

## 🚀 Quick Start

### Installation

```bash
# Install from PyPI (recommended)
pip install webscrape-ai

# Or install from source
git clone https://github.com/gitstq/WebScrape-AI.git
cd WebScrape-AI
pip install -e .
```

### Basic Usage

```python
from webscrape_ai import WebScraper

# Create a scraper
scraper = WebScraper()

# Scrape a URL
result = scraper.scrape("https://en.wikipedia.org/wiki/Web_scraping")

# Access the results
print(result.markdown)           # Markdown content
print(result.metadata.title)     # Page title
print(len(result.links))         # Number of links found
print(len(result.images))        # Number of images found
```

### CLI Usage

```bash
# Scrape a single URL
webscrape-ai scrape https://example.com

# Save to file
webscrape-ai scrape https://example.com -o output.md

# Get page metadata
webscrape-ai info https://example.com

# Batch scrape from file
webscrape-ai batch urls.txt -o ./output
```

---

## 📖 Detailed Usage Guide

### Python API

#### Basic Scraping

```python
from webscrape_ai import WebScraper, ScrapeOptions

# With default options
scraper = WebScraper()
result = scraper.scrape("https://example.com")

# With custom options
options = ScrapeOptions(
    include_images=False,
    include_links=True,
    timeout=60,
    user_agent="MyBot/1.0"
)
scraper = WebScraper(options)
result = scraper.scrape("https://example.com")
```

#### Async Batch Processing

```python
import asyncio
from webscrape_ai import AsyncWebScraper

async def main():
    urls = [
        "https://example.com/page1",
        "https://example.com/page2",
        "https://example.com/page3",
    ]
    
    async with AsyncWebScraper(max_concurrent=5) as scraper:
        results = await scraper.scrape_multiple(urls)
        
    for result in results:
        if result.success:
            print(f"✓ {result.url}: {len(result.markdown)} chars")
        else:
            print(f"✗ {result.url}: {result.error_message}")

asyncio.run(main())
```

#### Extracting Tables

```python
from webscrape_ai import WebScraper

scraper = WebScraper()
result = scraper.scrape("https://en.wikipedia.org/wiki/List_of_programming_languages")

for i, table in enumerate(result.tables):
    print(f"Table {i+1}:")
    print(f"  Headers: {table.headers}")
    print(f"  Rows: {len(table.rows)}")
```

### CLI Advanced Usage

```bash
# Scrape with verbose output
webscrape-ai scrape https://example.com -v

# JSON output format
webscrape-ai scrape https://example.com -f json -o data.json

# Batch scraping with custom concurrency
webscrape-ai batch urls.txt -c 10 -r 5.0 -o ./results

# Scrape without images
webscrape-ai scrape https://example.com --no-images
```

---

## 💡 Design Philosophy

### Why We Built This

Existing web scraping tools often produce messy, unstructured output that requires extensive post-processing before it can be used with LLMs. WebScrape-AI was designed from the ground up with AI workflows in mind:

1. **Clean Output**: No ads, navigation, or footer clutter
2. **Structured Data**: Tables, lists, and code blocks are properly formatted
3. **Rich Context**: Metadata extraction provides valuable context for AI processing
4. **Scalable**: Async architecture handles large-scale scraping efficiently

### Technical Choices

- **BeautifulSoup4 + lxml**: Robust HTML parsing
- **html2text**: High-quality Markdown conversion
- **trafilatura**: Advanced content extraction
- **Pydantic**: Type-safe data models
- **Rich**: Beautiful terminal output

---

## 📦 Packaging & Deployment

### Building from Source

```bash
# Clone the repository
git clone https://github.com/gitstq/WebScrape-AI.git
cd WebScrape-AI

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install in development mode
pip install -e ".[dev]"

# Run tests
pytest tests/ -v
```

### Publishing to PyPI

```bash
# Build distribution
python -m build

# Upload to PyPI
python -m twine upload dist/*
```

---

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

### Development Setup

```bash
# Fork and clone
git clone https://github.com/YOUR_USERNAME/WebScrape-AI.git
cd WebScrape-AI

# Install development dependencies
pip install -e ".[dev]"

# Run pre-commit hooks
pre-commit install

# Run tests
pytest tests/ -v --cov=webscrape_ai
```

### Reporting Issues

- 🐛 **Bug Reports**: [Open an issue](https://github.com/gitstq/WebScrape-AI/issues/new?template=bug_report.md)
- 💡 **Feature Requests**: [Open an issue](https://github.com/gitstq/WebScrape-AI/issues/new?template=feature_request.md)
- 📖 **Documentation**: [Open an issue](https://github.com/gitstq/WebScrape-AI/issues/new)

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- Inspired by [crawl4ai](https://github.com/unclecode/crawl4ai) and other excellent web scraping tools
- Built with ❤️ for the AI community

---

<p align="center">
  <strong>⭐ Star us on GitHub if you find this project useful!</strong>
</p>

<p align="center">
  <a href="https://github.com/gitstq/WebScrape-AI">GitHub</a> •
  <a href="https://github.com/gitstq/WebScrape-AI/issues">Issues</a> •
  <a href="https://github.com/gitstq/WebScrape-AI/releases">Releases</a>
</p>
