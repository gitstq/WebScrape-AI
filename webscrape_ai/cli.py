"""
Command-line interface for WebScrape-AI
"""

import sys
import json
import asyncio
from typing import Optional, List
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table as RichTable
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.syntax import Syntax

from .scraper import WebScraper
from .async_scraper import AsyncWebScraper
from .models import ScrapeOptions, OutputFormat


console = Console()


@click.group()
@click.version_option(version="1.0.0", prog_name="webscrape-ai")
def cli():
    """
    🚀 WebScrape-AI: Intelligent Web Content Scraper for LLMs
    
    Extract clean, structured content from web pages and convert them
    to LLM-friendly Markdown format.
    
    Examples:
        webscrape-ai scrape https://example.com
        webscrape-ai batch urls.txt --output results/
    """
    pass


@cli.command()
@click.argument('url')
@click.option('--output', '-o', type=click.Path(), help='Output file path')
@click.option('--format', '-f', 'output_format', 
              type=click.Choice(['markdown', 'html', 'text', 'json']),
              default='markdown', help='Output format')
@click.option('--no-images', is_flag=True, help='Exclude images from output')
@click.option('--no-links', is_flag=True, help='Exclude links from output')
@click.option('--no-tables', is_flag=True, help='Exclude tables from output')
@click.option('--no-metadata', is_flag=True, help='Exclude metadata extraction')
@click.option('--timeout', '-t', default=30, help='Request timeout in seconds')
@click.option('--user-agent', '-u', help='Custom User-Agent string')
@click.option('--proxy', '-p', help='Proxy URL')
@click.option('--verbose', '-v', is_flag=True, help='Verbose output')
def scrape(
    url: str,
    output: Optional[str],
    output_format: str,
    no_images: bool,
    no_links: bool,
    no_tables: bool,
    no_metadata: bool,
    timeout: int,
    user_agent: Optional[str],
    proxy: Optional[str],
    verbose: bool
):
    """
    Scrape a single URL
    
    URL: The webpage URL to scrape
    """
    options = ScrapeOptions(
        output_format=OutputFormat(output_format),
        include_images=not no_images,
        include_links=not no_links,
        include_tables=not no_tables,
        extract_metadata=not no_metadata,
        timeout=timeout,
        user_agent=user_agent,
        proxy=proxy
    )
    
    scraper = WebScraper(options)
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        console=console
    ) as progress:
        task = progress.add_task(f"Scraping {url}...", total=None)
        
        result = scraper.scrape(url, options)
        progress.update(task, completed=True)
    
    if not result.success:
        console.print(f"[red]Error: {result.error_message}[/red]")
        sys.exit(1)
    
    # Display results
    if verbose:
        _display_verbose_result(result)
    else:
        console.print(result.markdown)
    
    # Save to file if specified
    if output:
        _save_result(result, output, output_format)
        console.print(f"[green]✓ Saved to {output}[/green]")


@cli.command(name="batch")
@click.argument('urls_file', type=click.Path(exists=True))
@click.option('--output-dir', '-o', type=click.Path(), default='./output',
              help='Output directory')
@click.option('--format', '-f', 'output_format',
              type=click.Choice(['markdown', 'json']),
              default='markdown', help='Output format')
@click.option('--concurrent', '-c', default=5, help='Maximum concurrent requests')
@click.option('--rate', '-r', default=2.0, help='Requests per second')
@click.option('--timeout', '-t', default=30, help='Request timeout in seconds')
@click.option('--verbose', '-v', is_flag=True, help='Verbose output')
def batch_scrape(
    urls_file: str,
    output_dir: str,
    output_format: str,
    concurrent: int,
    rate: float,
    timeout: int,
    verbose: bool
):
    """
    Scrape multiple URLs from a file
    
    URLS_FILE: Path to file containing URLs (one per line)
    """
    # Read URLs
    with open(urls_file, 'r') as f:
        urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
    
    if not urls:
        console.print("[red]Error: No URLs found in file[/red]")
        sys.exit(1)
    
    console.print(f"[blue]Found {len(urls)} URLs to scrape[/blue]")
    
    # Create output directory
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    options = ScrapeOptions(
        output_format=OutputFormat(output_format),
        timeout=timeout
    )
    
    # Run async scraping
    async def run_batch():
        async with AsyncWebScraper(options, max_concurrent=concurrent, requests_per_second=rate) as scraper:
            results = await scraper.scrape_multiple(urls, options)
        return results
    
    results = asyncio.run(run_batch())
    
    # Save results
    success_count = sum(1 for r in results if r.success)
    
    for i, result in enumerate(results):
        if result.success:
            filename = f"page_{i+1:03d}.md" if output_format == 'markdown' else f"page_{i+1:03d}.json"
            filepath = output_path / filename
            _save_result(result, str(filepath), output_format)
    
    # Display summary
    table = RichTable(title="Scraping Results")
    table.add_column("URL", style="cyan", no_wrap=True)
    table.add_column("Status", justify="center")
    table.add_column("Duration", justify="right")
    table.add_column("Size", justify="right")
    
    for result in results:
        status = "[green]✓[/green]" if result.success else f"[red]✗ {result.error_message}[/red]"
        duration = f"{result.duration_seconds:.2f}s"
        size = f"{len(result.markdown)} chars" if result.success else "-"
        
        url_display = result.url[:50] + "..." if len(result.url) > 50 else result.url
        table.add_row(url_display, status, duration, size)
    
    console.print(table)
    console.print(f"\n[green]✓ Successfully scraped {success_count}/{len(urls)} URLs[/green]")
    console.print(f"[blue]Results saved to: {output_path.absolute()}[/blue]")


@cli.command()
@click.argument('url')
def info(url: str):
    """
    Display metadata information about a webpage
    
    URL: The webpage URL to analyze
    """
    options = ScrapeOptions(extract_metadata=True)
    scraper = WebScraper(options)
    
    with console.status("[bold green]Fetching page info..."):
        result = scraper.scrape(url, options)
    
    if not result.success:
        console.print(f"[red]Error: {result.error_message}[/red]")
        sys.exit(1)
    
    meta = result.metadata
    
    # Build info panel
    info_text = f"""
[bold]Title:[/bold] {meta.title or 'N/A'}
[bold]Description:[/bold] {meta.description or 'N/A'}
[bold]Author:[/bold] {meta.author or 'N/A'}
[bold]Language:[/bold] {meta.language or 'N/A'}
[bold]Published:[/bold] {meta.published_date.isoformat() if meta.published_date else 'N/A'}
[bold]Modified:[/bold] {meta.modified_date.isoformat() if meta.modified_date else 'N/A'}
[bold]Canonical URL:[/bold] {meta.canonical_url or 'N/A'}

[bold]Keywords:[/bold] {', '.join(meta.keywords) if meta.keywords else 'N/A'}

[bold]Open Graph Tags:[/bold]
{chr(10).join(f'  {k}: {v}' for k, v in meta.og_tags.items()) if meta.og_tags else '  N/A'}

[bold]Twitter Tags:[/bold]
{chr(10).join(f'  {k}: {v}' for k, v in meta.twitter_tags.items()) if meta.twitter_tags else '  N/A'}
    """
    
    console.print(Panel(info_text, title=f"Page Info: {url}", border_style="blue"))


def _display_verbose_result(result):
    """Display detailed scraping results"""
    console.print(Panel(result.markdown[:1000] + "..." if len(result.markdown) > 1000 else result.markdown,
                       title="Content Preview", border_style="green"))
    
    # Metadata
    if result.metadata.title:
        console.print(f"[bold]Title:[/bold] {result.metadata.title}")
    
    # Stats
    stats = f"""
[bold]Links found:[/bold] {len(result.links)}
[bold]Images found:[/bold] {len(result.images)}
[bold]Tables found:[/bold] {len(result.tables)}
[bold]Content length:[/bold] {len(result.markdown)} characters
[bold]Duration:[/bold] {result.duration_seconds:.2f}s
[bold]Status:[/bold] {result.status_code}
    """
    console.print(Panel(stats, title="Statistics", border_style="blue"))
    
    # Show first few links
    if result.links:
        console.print("\n[bold]Links:[/bold]")
        for link in result.links[:5]:
            console.print(f"  • [cyan]{link.text[:50]}[/cyan] -> {link.url[:60]}...")


def _save_result(result, filepath: str, format_type: str):
    """Save result to file"""
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    
    if format_type == 'json':
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(result.to_dict(), f, indent=2, ensure_ascii=False, default=str)
    else:
        # Markdown format
        content = f"""# {result.metadata.title or 'Untitled'}

**URL:** {result.url}
**Scraped:** {result.scrape_time.isoformat()}

---

{result.markdown}
"""
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)


def main():
    """Entry point for the CLI"""
    cli()


if __name__ == '__main__':
    main()
