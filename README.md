# Crawl4AI → Supabase Pipeline

A Python-based web scraping pipeline that respects robots.txt, crawls target websites using Crawl4AI, and stores data in Supabase.

## Project Structure

```
crawl4ai/
├── config/
│   └── sites.yaml           # Configuration for target sites
├── src/
│   ├── robots_checker.py    # Robots.txt parser and validator
│   ├── crawler.py           # Main crawling logic
│   ├── transformer.py       # Data normalization
│   └── supabase_client.py   # Supabase integration
├── examples/
│   └── check_robots.py      # Example: Check robots.txt
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Step 1: Robots.txt Compliance ✓

The first and most critical step is respecting robots.txt and legal constraints.

### Features:
- Fetches and parses robots.txt from target hosts
- Checks User-agent rules and allowed/disallowed paths
- Respects Crawl-delay directives
- Caches robots.txt to avoid repeated requests

### Usage:
```python
from src.robots_checker import RobotsChecker

checker = RobotsChecker(user_agent="MyHealthBot/1.0")
can_crawl = checker.can_fetch("https://www.epid.gov.lk/news")
delay = checker.get_crawl_delay("https://www.epid.gov.lk")
```

## Installation

```bash
pip install -r requirements.txt
```

## Legal & Ethical Guidelines

⚠️ **Always:**
- Check and obey robots.txt
- Respect Crawl-delay directives
- Review Terms of Service
- Don't scrape personal data without permission
- Use appropriate rate limiting
- Identify your bot with a proper User-Agent

## Next Steps

- Step 2: Plan what to scrape
- Step 3: Set up Crawl4AI environment
- Step 4-10: Follow the guide...
