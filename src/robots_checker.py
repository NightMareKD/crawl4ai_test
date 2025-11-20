"""
Robots.txt Parser and Validator
Checks robots.txt compliance before crawling any URL.
"""

import urllib.robotparser
from urllib.parse import urlparse
from typing import Optional, Dict
import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RobotsChecker:
    """
    Manages robots.txt parsing and compliance checking for web crawling.
    
    Features:
    - Fetches and parses robots.txt files
    - Checks if URLs can be crawled based on User-agent rules
    - Retrieves Crawl-delay directives
    - Caches robots.txt to minimize repeated requests
    """
    
    def __init__(self, user_agent: str = "Crawl4AIBot/1.0"):
        """
        Initialize the RobotsChecker.
        
        Args:
            user_agent: The User-agent string to identify your bot
        """
        self.user_agent = user_agent
        self._parsers: Dict[str, urllib.robotparser.RobotFileParser] = {}
        self._last_fetch: Dict[str, float] = {}
        self._cache_duration = 3600  # Cache for 1 hour
        
    def _get_robots_url(self, url: str) -> str:
        """
        Construct the robots.txt URL from any page URL.
        
        Args:
            url: Any URL from the target site
            
        Returns:
            The robots.txt URL for that site
        """
        parsed = urlparse(url)
        return f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    
    def _get_parser(self, url: str) -> urllib.robotparser.RobotFileParser:
        """
        Get or create a RobotFileParser for the given URL's host.
        
        Args:
            url: Any URL from the target site
            
        Returns:
            Configured RobotFileParser instance
        """
        robots_url = self._get_robots_url(url)
        current_time = time.time()
        
        # Check if we need to refresh the cache
        if robots_url in self._parsers:
            last_fetch = self._last_fetch.get(robots_url, 0)
            if current_time - last_fetch < self._cache_duration:
                return self._parsers[robots_url]
        
        # Fetch and parse robots.txt
        logger.info(f"Fetching robots.txt from: {robots_url}")
        parser = urllib.robotparser.RobotFileParser()
        parser.set_url(robots_url)
        
        try:
            parser.read()
            self._parsers[robots_url] = parser
            self._last_fetch[robots_url] = current_time
            logger.info(f"✓ Successfully loaded robots.txt from {robots_url}")
        except Exception as e:
            logger.warning(f"⚠ Failed to fetch robots.txt from {robots_url}: {e}")
            # If we can't fetch robots.txt, err on the side of caution
            logger.warning("⚠ Assuming all paths are disallowed due to fetch failure")
            
        return parser
    
    def can_fetch(self, url: str, user_agent: Optional[str] = None) -> bool:
        """
        Check if the given URL can be crawled according to robots.txt.
        
        Args:
            url: The URL to check
            user_agent: Override the default user agent (optional)
            
        Returns:
            True if crawling is allowed, False otherwise
        """
        agent = user_agent or self.user_agent
        parser = self._get_parser(url)
        
        try:
            allowed = parser.can_fetch(agent, url)
            status = "✓ ALLOWED" if allowed else "✗ DISALLOWED"
            logger.info(f"{status}: {url} (User-agent: {agent})")
            return allowed
        except Exception as e:
            logger.error(f"Error checking robots.txt for {url}: {e}")
            return False  # Default to not allowing if there's an error
    
    def get_crawl_delay(self, url: str, user_agent: Optional[str] = None) -> Optional[float]:
        """
        Get the Crawl-delay directive from robots.txt.
        
        Args:
            url: Any URL from the target site
            user_agent: Override the default user agent (optional)
            
        Returns:
            Crawl delay in seconds, or None if not specified
        """
        agent = user_agent or self.user_agent
        parser = self._get_parser(url)
        
        try:
            delay = parser.crawl_delay(agent)
            if delay:
                logger.info(f"Crawl-delay for {urlparse(url).netloc}: {delay} seconds")
            else:
                logger.info(f"No Crawl-delay specified for {urlparse(url).netloc}")
            return delay
        except Exception as e:
            logger.error(f"Error getting Crawl-delay for {url}: {e}")
            return None
    
    def get_request_rate(self, url: str, user_agent: Optional[str] = None) -> Optional[tuple]:
        """
        Get the Request-rate directive from robots.txt.
        
        Args:
            url: Any URL from the target site
            user_agent: Override the default user agent (optional)
            
        Returns:
            Tuple of (requests, seconds) or None if not specified
        """
        agent = user_agent or self.user_agent
        parser = self._get_parser(url)
        
        try:
            rate = parser.request_rate(agent)
            if rate:
                logger.info(f"Request-rate for {urlparse(url).netloc}: {rate.requests} requests per {rate.seconds} seconds")
                return (rate.requests, rate.seconds)
            return None
        except Exception as e:
            logger.error(f"Error getting Request-rate for {url}: {e}")
            return None
    
    def check_site_accessibility(self, base_url: str, test_paths: list[str]) -> dict:
        """
        Check multiple paths on a site for crawlability.
        
        Args:
            base_url: Base URL of the site (e.g., "https://example.com")
            test_paths: List of paths to test (e.g., ["/news", "/about"])
            
        Returns:
            Dictionary with results for each path
        """
        results = {
            "base_url": base_url,
            "user_agent": self.user_agent,
            "crawl_delay": self.get_crawl_delay(base_url),
            "request_rate": self.get_request_rate(base_url),
            "paths": {}
        }
        
        for path in test_paths:
            full_url = base_url.rstrip('/') + '/' + path.lstrip('/')
            results["paths"][path] = self.can_fetch(full_url)
        
        return results


def main():
    """Example usage of RobotsChecker"""
    checker = RobotsChecker(user_agent="HealthDataBot/1.0")
    
    # Example: Check Sri Lanka Ministry of Health sites
    test_sites = [
        {
            "name": "Epidemiology Unit",
            "base": "https://www.epid.gov.lk",
            "paths": ["/", "/news", "/web/index.php"]
        },
        {
            "name": "Lady Ridgeway Hospital",
            "base": "https://lrh.health.gov.lk",
            "paths": ["/", "/news", "/about"]
        },
        {
            "name": "Ministry of Health",
            "base": "https://health.gov.lk",
            "paths": ["/", "/news", "/press-releases"]
        }
    ]
    
    print("=" * 70)
    print("ROBOTS.TXT COMPLIANCE CHECK")
    print("=" * 70)
    print()
    
    for site in test_sites:
        print(f"\n{'='*70}")
        print(f"Site: {site['name']}")
        print(f"URL: {site['base']}")
        print(f"{'='*70}")
        
        results = checker.check_site_accessibility(site['base'], site['paths'])
        
        print(f"\nCrawl Settings:")
        print(f"  Crawl-delay: {results['crawl_delay'] or 'Not specified (use reasonable default)'}")
        print(f"  Request-rate: {results['request_rate'] or 'Not specified'}")
        
        print(f"\nPath Accessibility:")
        for path, allowed in results['paths'].items():
            status = "✓ ALLOWED" if allowed else "✗ BLOCKED"
            print(f"  {status}: {path}")
    
    print("\n" + "=" * 70)
    print("✓ Robots.txt compliance check complete!")
    print("=" * 70)


if __name__ == "__main__":
    main()
