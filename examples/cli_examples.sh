#!/bin/bash

# WebScrape-AI CLI Usage Examples

echo "======================================"
echo "WebScrape-AI CLI Examples"
echo "======================================"

# 1. Basic scraping
echo -e "\n1. Basic scraping:"
echo "   webscrape-ai scrape https://example.com"

# 2. Scrape with output file
echo -e "\n2. Scrape with output file:"
echo "   webscrape-ai scrape https://example.com -o output.md"

# 3. Scrape with JSON output
echo -e "\n3. Scrape with JSON output:"
echo "   webscrape-ai scrape https://example.com -f json -o output.json"

# 4. Scrape with verbose output
echo -e "\n4. Scrape with verbose output:"
echo "   webscrape-ai scrape https://example.com -v"

# 5. Scrape without images
echo -e "\n5. Scrape without images:"
echo "   webscrape-ai scrape https://example.com --no-images"

# 6. Scrape with custom timeout
echo -e "\n6. Scrape with custom timeout:"
echo "   webscrape-ai scrape https://example.com -t 60"

# 7. Get page info/metadata
echo -e "\n7. Get page info/metadata:"
echo "   webscrape-ai info https://example.com"

# 8. Batch scraping from file
echo -e "\n8. Batch scraping from file:"
echo "   webscrape-ai batch urls.txt -o ./output"

# 9. Batch scraping with custom concurrency
echo -e "\n9. Batch scraping with custom concurrency:"
echo "   webscrape-ai batch urls.txt -c 10 -r 5.0"

# 10. Using short command alias
echo -e "\n10. Using short command alias:"
echo "   wscrape scrape https://example.com"

echo -e "\n======================================"
echo "For more help: webscrape-ai --help"
echo "======================================"
