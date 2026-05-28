"""
Tests for the converters module
"""

import pytest
from webscrape_ai.converters import MarkdownConverter, HTMLToMarkdown, TableToMarkdown


class TestMarkdownConverter:
    """Test cases for MarkdownConverter"""
    
    def test_convert_simple_html(self):
        """Test converting simple HTML"""
        converter = MarkdownConverter()
        html = "<h1>Title</h1><p>Paragraph text</p>"
        
        result = converter.convert(html)
        
        assert "# Title" in result
        assert "Paragraph text" in result
    
    def test_convert_with_links(self):
        """Test converting HTML with links"""
        converter = MarkdownConverter()
        html = '<p>Visit <a href="https://example.com">Example</a></p>'
        
        result = converter.convert(html, "https://base.com")
        
        assert "[Example]" in result
        assert "https://example.com" in result
    
    def test_convert_empty_html(self):
        """Test converting empty HTML"""
        converter = MarkdownConverter()
        
        result = converter.convert("")
        
        assert result == ""
    
    def test_convert_complex_structure(self):
        """Test converting complex HTML structure"""
        converter = MarkdownConverter()
        html = """
        <article>
            <h1>Article Title</h1>
            <p>This is a paragraph with <strong>bold</strong> and <em>italic</em> text.</p>
            <ul>
                <li>Item 1</li>
                <li>Item 2</li>
            </ul>
        </article>
        """
        
        result = converter.convert(html)
        
        assert "# Article Title" in result
        assert "**bold**" in result
        assert "*italic*" in result
        assert "- Item 1" in result or "* Item 1" in result


class TestTableToMarkdown:
    """Test cases for TableToMarkdown"""
    
    def test_convert_simple_table(self):
        """Test converting a simple table"""
        converter = TableToMarkdown()
        html = """
        <table>
            <thead>
                <tr><th>Name</th><th>Age</th></tr>
            </thead>
            <tbody>
                <tr><td>John</td><td>30</td></tr>
                <tr><td>Jane</td><td>25</td></tr>
            </tbody>
        </table>
        """
        
        result = converter.convert(html)
        
        assert "| Name | Age |" in result
        assert "| John | 30 |" in result
        assert "| Jane | 25 |" in result
    
    def test_convert_table_without_thead(self):
        """Test converting table without thead"""
        converter = TableToMarkdown()
        html = """
        <table>
            <tr><th>Name</th><th>Value</th></tr>
            <tr><td>Test</td><td>123</td></tr>
        </table>
        """
        
        result = converter.convert(html)
        
        assert "| Name | Value |" in result
        assert "| Test | 123 |" in result
    
    def test_convert_empty_table(self):
        """Test converting empty table"""
        converter = TableToMarkdown()
        html = "<table></table>"
        
        result = converter.convert(html)
        
        assert result == ""


class TestHTMLToMarkdown:
    """Test cases for HTMLToMarkdown"""
    
    def test_basic_conversion(self):
        """Test basic HTML to Markdown conversion"""
        converter = HTMLToMarkdown()
        html = "<h2>Subtitle</h2><p>Content here</p>"
        
        result = converter.convert(html)
        
        assert "## Subtitle" in result
        assert "Content here" in result
