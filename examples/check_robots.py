"""
Example: How to check robots.txt before crawling

This demonstrates Step 1 of the Crawl4AI → Supabase pipeline:
Reading and obeying robots.txt and legal constraints.
"""

import sys
import os

# Add parent directory to path to import our modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.robots_checker import RobotsChecker


def example_basic_check():
    """Basic example: Check if we can crawl a URL"""
    print("\n" + "="*70)
    print("EXAMPLE 1: Basic Robots.txt Check")
    print("="*70 + "\n")
    
    checker = RobotsChecker(user_agent="HealthDataBot/1.0")
    
    # Check a specific URL
    url = "https://www.epid.gov.lk/news"
    can_crawl = checker.can_fetch(url)
    
    if can_crawl:
        print(f"✓ You CAN crawl: {url}")
        delay = checker.get_crawl_delay(url)
        if delay:
            print(f"  → Wait {delay} seconds between requests")
        else:
            print(f"  → No specific delay required (use reasonable default, e.g., 1-2 seconds)")
    else:
        print(f"✗ You CANNOT crawl: {url}")
        print(f"  → This URL is blocked by robots.txt")


def example_site_audit():
    """Advanced example: Audit multiple sites"""
    print("\n" + "="*70)
    print("EXAMPLE 2: Multi-Site Robots.txt Audit")
    print("="*70 + "\n")
    
    checker = RobotsChecker(user_agent="HealthDataBot/1.0")
    
    # Sites to check
    sites_to_audit = [
        {
            "name": "Epidemiology Unit",
            "base": "https://www.epid.gov.lk",
            "test_paths": ["/", "/news", "/reports", "/admin"]
        },
        {
            "name": "Ministry of Health",
            "base": "https://health.gov.lk",
            "test_paths": ["/", "/news", "/press-releases", "/admin"]
        }
    ]
    
    for site in sites_to_audit:
        print(f"\n{'─'*70}")
        print(f"📋 Auditing: {site['name']}")
        print(f"🌐 Base URL: {site['base']}")
        print(f"{'─'*70}")
        
        # Get crawl delay
        delay = checker.get_crawl_delay(site['base'])
        print(f"\n⏱  Crawl Delay: {delay if delay else 'Not specified (use 1-2 sec default)'}")
        
        # Check each path
        print(f"\n📁 Path Accessibility:")
        for path in site['test_paths']:
            full_url = site['base'].rstrip('/') + path
            allowed = checker.can_fetch(full_url)
            status = "✓ ALLOWED" if allowed else "✗ BLOCKED"
            icon = "🟢" if allowed else "🔴"
            print(f"   {icon} {status:12} → {path}")


def example_pre_crawl_validation():
    """Example: Validate URLs before starting a crawl job"""
    print("\n" + "="*70)
    print("EXAMPLE 3: Pre-Crawl Validation")
    print("="*70 + "\n")
    
    checker = RobotsChecker(user_agent="HealthDataBot/1.0")
    
    # URLs you want to crawl
    target_urls = [
        "https://www.epid.gov.lk/news",
        "https://www.epid.gov.lk/reports",
        "https://health.gov.lk/news",
        "https://health.gov.lk/admin",  # This will likely be blocked
    ]
    
    print("🔍 Validating URLs before crawl...\n")
    
    allowed_urls = []
    blocked_urls = []
    
    for url in target_urls:
        if checker.can_fetch(url):
            allowed_urls.append(url)
            print(f"✓ {url}")
        else:
            blocked_urls.append(url)
            print(f"✗ {url}")
    
    print(f"\n📊 Summary:")
    print(f"   ✓ Allowed: {len(allowed_urls)}/{len(target_urls)}")
    print(f"   ✗ Blocked: {len(blocked_urls)}/{len(target_urls)}")
    
    if blocked_urls:
        print(f"\n⚠  WARNING: {len(blocked_urls)} URL(s) blocked by robots.txt")
        print(f"   These URLs will be skipped during crawling.")
    
    return allowed_urls


def main():
    """Run all examples"""
    print("\n" + "="*70)
    print("ROBOTS.TXT COMPLIANCE - STEP 1 EXAMPLES")
    print("="*70)
    print("\n⚠  IMPORTANT: Always respect robots.txt before crawling!")
    print("   - Prevents legal issues")
    print("   - Avoids IP blocks")
    print("   - Reduces server load")
    print("   - Shows ethical scraping practices")
    
    # Run examples
    example_basic_check()
    example_site_audit()
    allowed = example_pre_crawl_validation()
    
    print("\n" + "="*70)
    print("✓ Step 1 Complete: Robots.txt compliance implemented!")
    print("="*70)
    print("\nNext steps:")
    print("  → Step 2: Plan what to scrape (select pages & fields)")
    print("  → Step 3: Set up Crawl4AI environment")
    print("  → Step 4-10: Continue with the pipeline...")
    print()


if __name__ == "__main__":
    main()
