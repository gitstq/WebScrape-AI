"""
Basic usage examples for WebScrape-AI
"""

from webscrape_ai import WebScraper, ScrapeOptions


def example_basic_scrape():
    """Basic scraping example"""
    # Create a scraper with default options
    scraper = WebScraper()
    
    # Scrape a URL
    result = scraper.scrape("https://en.wikipedia.org/wiki/Web_scraping")
    
    if result.success:
        print(f"Title: {result.metadata.title}")
        print(f"Content length: {len(result.markdown)} characters")
        print(f"\nFirst 500 characters:")
        print(result.markdown[:500])
    else:
        print(f"Error: {result.error_message}")


def example_custom_options():
    """Scraping with custom options"""
    # Create custom options
    options = ScrapeOptions(
        include_images=False,
        include_links=True,
        timeout=60,
        user_agent="MyBot/1.0"
    )
    
    scraper = WebScraper(options)
    result = scraper.scrape("https://example.com")
    
    if result.success:
        print(f"Found {len(result.links)} links")
        for link in result.links[:5]:
            print(f"  - {link.text}: {link.url}")


def example_batch_scraping():
    """Batch scraping example"""
    urls = [
        "https://example.com",
        "https://httpbin.org/html",
    ]
    
    scraper = WebScraper()
    results = scraper.scrape_multiple(urls)
    
    for result in results:
        status = "✓" if result.success else "✗"
        print(f"{status} {result.url} - {result.duration_seconds:.2f}s")


def example_async_scraping():
    """Async scraping example"""
    import asyncio
    from webscrape_ai import AsyncWebScraper
    
    async def main():
        urls = [
            "https://example.com",
            "https://httpbin.org/html",
        ]
        
        async with AsyncWebScraper(max_concurrent=3) as scraper:
            results = await scraper.scrape_multiple(urls)
            
            for result in results:
                if result.success:
                    print(f"✓ {result.url}: {len(result.markdown)} chars")
                else:
                    print(f"✗ {result.url}: {result.error_message}")
    
    asyncio.run(main())


def example_extract_tables():
    """Extract tables from a webpage"""
    scraper = WebScraper()
    
    # Example with a page containing tables
    result = scraper.scrape("https://en.wikipedia.org/wiki/List_of_programming_languages")
    
    if result.success:
        print(f"Found {len(result.tables)} tables")
        
        for i, table in enumerate(result.tables[:3]):
            print(f"\nTable {i+1}:")
            if table.headers:
                print(f"  Headers: {table.headers}")
            print(f"  Rows: {len(table.rows)}")


if __name__ == "__main__":
    print("=" * 60)
    print("WebScrape-AI Basic Usage Examples")
    print("=" * 60)
    
    print("\n1. Basic Scraping:")
    print("-" * 40)
    example_basic_scrape()
    
    print("\n2. Custom Options:")
    print("-" * 40)
    example_custom_options()
    
    print("\n3. Batch Scraping:")
    print("-" * 40)
    example_batch_scraping()
    
    print("\n4. Async Scraping:")
    print("-" * 40)
    example_async_scraping()
    
    print("\n5. Table Extraction:")
    print("-" * 40)
    example_extract_tables()
