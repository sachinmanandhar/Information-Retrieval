# Coventry University Publications Web Crawler

A Selenium-based web crawler to extract publication data from Coventry University's School of Economics, Finance and Accounting research portal.

## Features

- **Complete Coverage**: Crawls ALL publications across ALL pages (770+ publications)
- **Efficient Extraction**: Extracts data from listing pages without visiting individual publication pages
- **Rich Data**: Captures title, authors, date, journal, type, volume, pages, and URL
- **Pagination Support**: Automatically navigates through all result pages
- **Robots.txt Compliance**: Fully respects `Crawl-Delay: 5` rule from robots.txt
- **Polite Crawling**: Implements intelligent delays and rate limiting
- **Cookie Banner Handling**: Automatically handles cookie consent banners
- **Progress Tracking**: Shows real-time progress and time estimates

## Installation

1. Install Python dependencies:

```bash
pip install -r requirements.txt
```

2. Ensure you have Chrome browser installed (the crawler will automatically download ChromeDriver)

## Usage

### Basic Usage (Crawl All Publications)

```bash
python crawler.py
```

### Test with Limited Pages

```bash
python test_crawler.py
```

### Custom Configuration

```python
from crawler import run_crawler

# Crawl first 5 pages only
run_crawler(headless=True, max_pages=5, output_dir="my_data")

# Crawl all publications (default)
run_crawler(headless=True, max_pages=None, output_dir="all_publications")
```

## Output

The crawler saves data to JSON format in the specified output directory:

```json
[
  {
    "title": "A Qard Hassan (Benevolent Loan) Crowdfunding Model for Refugee Finance",
    "url": "https://pureportal.coventry.ac.uk/en/publications/...",
    "authors": ["Hasan, R.", "Hassan, M. K.", "Miah, M. D."],
    "date": "11 Feb 2025",
    "journal": "In: Global Policy.",
    "type": "Article",
    "volume": "16",
    "pages": "p. 38-45"
  }
]
```

## Configuration

- **headless**: Run browser in background (default: True)
- **delay**: Delay between page requests in seconds (default: None = use robots.txt Crawl-Delay: 5)
- **max_pages**: Maximum pages to crawl (None for all pages)
- **output_dir**: Directory to save results (default: "data")

## Robots.txt Compliance

The crawler automatically respects the website's robots.txt rules:

```
User-Agent: *
Crawl-Delay: 5
Disallow: /*?*format=rss
Disallow: /*?*export=xls
```

- **Crawl-Delay: 5**: Waits minimum 5 seconds between requests
- **Maximum rate**: 12 requests per minute (60/5)
- **Automatic compliance**: No configuration needed
- **Progress tracking**: Shows estimated completion time

## Data Extracted

- **Title**: Publication title
- **Authors**: List of author names
- **Date**: Publication date
- **Journal**: Journal name
- **Type**: Publication type (Article, Chapter, etc.)
- **Volume**: Journal volume
- **Pages**: Page range
- **URL**: Direct link to publication

## Notes

- The crawler automatically detects the total number of publications (770+)
- Processes 50 publications per page
- Includes error handling and progress reporting
- Respects robots.txt with configurable delays
- Saves progress incrementally

## Troubleshooting

If you encounter issues:

1. **Chrome not found**: Ensure Chrome browser is installed
2. **Permission errors**: Check if the output directory is writable
3. **Network issues**: Increase the delay between requests
4. **Memory issues**: Process fewer pages at a time

## License

This project is for educational and research purposes. Please respect the website's terms of service and robots.txt file.
