# Job Board Scraper

A Python async web scraper that collects job listings from Reed.co.uk and stores them in a SQLite database.

## Features

- Asynchronous scraping with `aiohttp` for fast performance
- Retry logic with exponential backoff for reliability
- SQLite database storage with duplicate prevention
- JSON export with UTF-8 encoding
- Job description extraction from individual job pages
- Polite scraping with delays between requests

## Installation

```bash
pip install aiohttp beautifulsoup4 lxml
```

## Usage

```python
import asyncio
from scraper import scrape_all_pages
from database import save_all_database_to_file

base_url = "https://www.reed.co.uk/jobs/junior-python-developer-jobs-in-london"
jobs = asyncio.run(scrape_all_pages(base_url, 3, source='Reed'))
save_all_database_to_file()
```

## Project Structure

```
job-board-scraper/
├── scraper.py          # Main scraper (async + retry logic)
├── database.py         # Database operations + JSON export
├── test_scraper.py     # Unit tests
├── main_database.db    # SQLite database
├── requirements.txt    # Dependencies
└── README.md           # This file
```

## Data Collected

Each job listing includes:

| Field | Description |
|-------|-------------|
| title | Job title |
| company | Company name |
| location | Job location |
| salary | Salary range |
| url | Full URL to job posting |
| posted_date | When the job was posted |
| description | Full job description |
| source | Website source (Reed) |

## Running Tests

```bash
pip install pytest pytest-asyncio aioresponses
pytest test_scraper.py -v
```

## Sample Output

```json
{
    "title": "Junior Python Developer",
    "company": "Tech Corp",
    "location": "London",
    "salary": "£35,000 - £50,000 per annum",
    "url": "https://www.reed.co.uk/jobs/junior-python-developer/12345",
    "posted_date": "2 days ago",
    "description": "We are looking for a Junior Python Developer...",
    "source": "Reed"
}
```

## Performance

- 75 jobs from 3 pages in ~5 seconds
- Concurrent page scraping with `asyncio.gather()`
- 2-second delays between pages (polite scraping)
- 0.5-second delays between job description fetches

## License

MIT License