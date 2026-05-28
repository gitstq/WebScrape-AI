"""
HTML to Markdown converters for WebScrape-AI
"""

import re
from typing import Optional
from urllib.parse import urljoin, urlparse

import html2text
from markdownify import markdownify as md
from bs4 import BeautifulSoup


class MarkdownConverter:
    """Convert HTML to clean Markdown for LLM consumption"""
    
    def __init__(self):
        self.html2text_converter = html2text.HTML2Text()
        self._configure_html2text()
    
    def _configure_html2text(self):
        """Configure html2text for optimal LLM output"""
        self.html2text_converter.ignore_links = False
        self.html2text_converter.ignore_images = False
        self.html2text_converter.ignore_tables = False
        self.html2text_converter.body_width = 0  # Don't wrap lines
        self.html2text_converter.wrap_links = False
        self.html2text_converter.wrap_list_items = False
        self.html2text_converter.single_line_break = False
        self.html2text_converter.emphasis_mark = '*'
        self.html2text_converter.strong_mark = '**'
        self.html2text_converter.ul_item_mark = '-'
        self.html2text_converter.pad_tables = True
    
    def convert(self, html: str, base_url: str = "") -> str:
        """
        Convert HTML to Markdown
        
        Args:
            html: HTML content to convert
            base_url: Base URL for resolving relative links
            
        Returns:
            Clean Markdown string
        """
        if not html:
            return ""
        
        # Clean up HTML first
        html = self._preprocess_html(html, base_url)
        
        # Convert using html2text
        markdown = self.html2text_converter.handle(html)
        
        # Post-process the markdown
        markdown = self._postprocess_markdown(markdown)
        
        return markdown.strip()
    
    def _preprocess_html(self, html: str, base_url: str) -> str:
        """Preprocess HTML before conversion"""
        soup = BeautifulSoup(html, 'lxml')
        
        # Resolve relative URLs
        if base_url:
            for tag in soup.find_all(['a', 'img']):
                if tag.name == 'a' and tag.get('href'):
                    tag['href'] = urljoin(base_url, tag['href'])
                elif tag.name == 'img' and tag.get('src'):
                    tag['src'] = urljoin(base_url, tag['src'])
        
        # Remove script and style tags
        for script in soup.find_all(['script', 'style', 'noscript']):
            script.decompose()
        
        # Clean up empty paragraphs
        for p in soup.find_all('p'):
            if not p.get_text(strip=True):
                p.decompose()
        
        return str(soup)
    
    def _postprocess_markdown(self, markdown: str) -> str:
        """Clean up markdown after conversion"""
        # Remove excessive blank lines
        markdown = re.sub(r'\n{4,}', '\n\n\n', markdown)
        
        # Fix escaped characters
        markdown = markdown.replace('\\*', '*')
        markdown = markdown.replace('\\_', '_')
        
        # Clean up link formatting
        markdown = re.sub(r'\[\s*\]\(\s*\)', '', markdown)
        
        # Remove HTML comments
        markdown = re.sub(r'<!--.*?-->', '', markdown, flags=re.DOTALL)
        
        # Clean up code blocks
        markdown = self._fix_code_blocks(markdown)
        
        return markdown
    
    def _fix_code_blocks(self, markdown: str) -> str:
        """Fix code block formatting"""
        # Ensure code blocks have proper spacing
        lines = markdown.split('\n')
        result = []
        in_code_block = False
        
        for line in lines:
            if line.strip().startswith('```'):
                in_code_block = not in_code_block
                result.append(line)
            else:
                result.append(line)
        
        return '\n'.join(result)


class HTMLToMarkdown:
    """Alternative HTML to Markdown converter using markdownify"""
    
    def __init__(self):
        self.heading_style = "ATX"  # Use # style headings
    
    def convert(self, html: str, base_url: str = "") -> str:
        """Convert HTML to Markdown using markdownify"""
        if not html:
            return ""
        
        # Preprocess
        soup = BeautifulSoup(html, 'lxml')
        
        # Resolve URLs
        if base_url:
            for tag in soup.find_all(['a', 'img']):
                if tag.name == 'a' and tag.get('href'):
                    tag['href'] = urljoin(base_url, tag['href'])
                elif tag.name == 'img' and tag.get('src'):
                    tag['src'] = urljoin(base_url, tag['src'])
        
        # Convert
        markdown = md(str(soup), heading_style=self.heading_style)
        
        # Clean up
        markdown = self._clean_markdown(markdown)
        
        return markdown.strip()
    
    def _clean_markdown(self, markdown: str) -> str:
        """Clean up the generated markdown"""
        # Remove excessive newlines
        markdown = re.sub(r'\n{3,}', '\n\n', markdown)
        
        # Fix list formatting
        markdown = re.sub(r'^\s*[-*+]\s+', '- ', markdown, flags=re.MULTILINE)
        
        return markdown


class TableToMarkdown:
    """Convert HTML tables to Markdown format"""
    
    def convert(self, html_table: str) -> str:
        """Convert an HTML table to Markdown table"""
        soup = BeautifulSoup(html_table, 'lxml')
        table = soup.find('table')
        
        if not table:
            return ""
        
        # Extract headers
        headers = []
        thead = table.find('thead')
        if thead:
            header_row = thead.find('tr')
            if header_row:
                headers = [th.get_text(strip=True) for th in header_row.find_all(['th', 'td'])]
        
        # If no thead, use first row
        if not headers:
            first_row = table.find('tr')
            if first_row:
                headers = [cell.get_text(strip=True) for cell in first_row.find_all(['th', 'td'])]
        
        # Extract rows
        rows = []
        tbody = table.find('tbody') or table
        for row in tbody.find_all('tr'):
            # Skip header row if already processed
            if thead and row.find_parent('thead'):
                continue
                
            cells = row.find_all(['td', 'th'])
            if cells:
                row_data = [cell.get_text(strip=True) for cell in cells]
                if any(row_data):  # Skip empty rows
                    rows.append(row_data)
        
        # Build markdown table
        if not headers and not rows:
            return ""
        
        md_lines = []
        
        # Header row
        if headers:
            md_lines.append('| ' + ' | '.join(headers) + ' |')
            md_lines.append('|' + '|'.join(['---' for _ in headers]) + '|')
        
        # Data rows
        for row in rows:
            # Pad row to match header length
            while len(row) < len(headers):
                row.append('')
            md_lines.append('| ' + ' | '.join(row[:len(headers)]) + ' |')
        
        return '\n'.join(md_lines)
