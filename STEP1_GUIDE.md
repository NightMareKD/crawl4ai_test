"""
Step 1: Robots.txt Compliance - Quick Reference Guide
=====================================================

✓ COMPLETED: This module provides robots.txt checking before crawling.

Key Features:
-------------
1. Fetches and parses robots.txt from target hosts
2. Checks User-agent specific rules
3. Retrieves Crawl-delay and Request-rate directives
4. Caches robots.txt to reduce requests
5. Validates URLs before crawling

Usage Examples:
---------------

### Basic Check:
```python
from src.robots_checker import RobotsChecker

checker = RobotsChecker(user_agent="YourBot/1.0")

# Check if a URL can be crawled
if checker.can_fetch("https://example.com/page"):
    print("✓ Can crawl")
    delay = checker.get_crawl_delay("https://example.com")
    print(f"Wait {delay} seconds between requests")
else:
    print("✗ Cannot crawl - blocked by robots.txt")
```

### Batch Validation:
```python
urls_to_crawl = [
    "https://example.com/news",
    "https://example.com/about",
    "https://example.com/admin"
]

allowed = [url for url in urls_to_crawl if checker.can_fetch(url)]
print(f"Can crawl {len(allowed)} out of {len(urls_to_crawl)} URLs")
```

### Site Audit:
```python
results = checker.check_site_accessibility(
    base_url="https://example.com",
    test_paths=["/news", "/about", "/admin"]
)

print(f"Crawl delay: {results['crawl_delay']}")
for path, allowed in results['paths'].items():
    print(f"{path}: {'✓' if allowed else '✗'}")
```

Legal & Ethical Guidelines:
---------------------------
⚠️ ALWAYS:
- Check robots.txt BEFORE crawling
- Respect Crawl-delay directives
- Review Terms of Service
- Use proper User-Agent identification
- Implement rate limiting
- Don't scrape personal/protected data
- Add retry logic with exponential backoff
- Log all crawl activities

⚠️ NEVER:
- Ignore robots.txt rules
- Overwhelm servers with requests
- Scrape login-protected content without permission
- Remove User-Agent identification
- Crawl during peak hours without throttling

Recommended Settings:
---------------------
- User-Agent: "YourBotName/Version (+https://yoursite.com/bot)"
- Default delay: 1-2 seconds (if no Crawl-delay specified)
- Max concurrent requests: 3-5
- Timeout: 30 seconds
- Retry attempts: 3
- Backoff factor: 2

Common robots.txt Directives:
-----------------------------
User-agent: *               # Applies to all crawlers
Disallow: /admin/          # Block this path
Disallow: /private/
Allow: /public/            # Explicitly allow
Crawl-delay: 5             # Wait 5 seconds between requests
Sitemap: /sitemap.xml      # Location of sitemap

Testing:
--------
Run the example script:
```bash
python examples/check_robots.py
```

This will:
1. Check robots.txt for Sri Lanka Ministry of Health sites
2. Display Crawl-delay settings
3. Show which paths are allowed/blocked
4. Validate a batch of URLs

Integration with Crawl4AI:
--------------------------
Before running Crawl4AI jobs, use RobotsChecker to:
1. Validate all seed URLs
2. Get recommended crawl delays
3. Filter out blocked paths
4. Configure crawler politeness settings

Next Steps (Steps 2-10):
------------------------
Step 2: Plan what to scrape (select pages & fields)
Step 3: Set up Crawl4AI environment
Step 4: Create Crawl4AI jobs/rules
Step 5: Extract & normalize data
Step 6: Set up Supabase database
Step 7: Build the pipeline
Step 8: Add rate limiting & monitoring
Step 9: Schedule & deploy
Step 10: Test & iterate

Troubleshooting:
----------------
Q: robots.txt fetch fails with SSL error
A: Site may have certificate issues. Manually verify the site and
   consider adding SSL verification handling for production use.

Q: No Crawl-delay specified
A: Use a conservative default (1-2 seconds) to be safe.

Q: robots.txt allows everything
A: Still implement rate limiting! robots.txt is minimum compliance.

Q: How to handle dynamic robots.txt?
A: Our checker caches for 1 hour. Adjust cache_duration if needed.

Support:
--------
- robots.txt spec: https://www.robotstxt.org/
- urllib.robotparser docs: https://docs.python.org/3/library/urllib.robotparser.html
- Web scraping ethics: https://www.scrapehero.com/web-scraping-ethics/
