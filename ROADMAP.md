# Crawl4AI → Supabase Pipeline - Complete Implementation Roadmap

**Project Goal:** Build an ethical, production-ready web scraping pipeline that crawls health ministry websites in Sri Lanka, extracts structured data, and stores it in Supabase for analysis and monitoring.

**Timeline:** 10 Steps | Current Status: Step 1 Complete ✓

---

## Overview Architecture

```
┌─────────────────┐
│  Target Sites   │  (epid.gov.lk, health.gov.lk, lrh.health.gov.lk)
│  robots.txt     │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Step 1: ✓      │  Robots.txt Compliance Check
│  RobotsChecker  │  • Fetch & parse robots.txt
└────────┬────────┘  • Check allowed paths & delays
         │
         ▼
┌─────────────────┐
│  Step 2: ⏳     │  Planning & Discovery
│  Site Planner   │  • Fetch sitemaps
└────────┬────────┘  • Analyze page structure
         │           • Define extraction spec
         ▼
┌─────────────────┐
│  Step 3-4:      │  Crawl4AI Setup & Configuration
│  Crawler Setup  │  • Install Crawl4AI (Docker/pip)
└────────┬────────┘  • Create crawl jobs per site
         │           • Configure politeness rules
         ▼
┌─────────────────┐
│  Step 5:        │  Data Transformation
│  Transformer    │  • Normalize extracted data
└────────┬────────┘  • Clean dates → ISO8601
         │           • Dedupe by canonical URL
         ▼
┌─────────────────┐
│  Step 6-7:      │  Supabase Integration
│  DB & Pipeline  │  • Create Supabase project
└────────┬────────┘  • Define schema
         │           • Upsert pipeline
         ▼
┌─────────────────┐
│  Step 8:        │  Production Hardening
│  Monitoring     │  • Rate limiting
└────────┬────────┘  • Retry logic
         │           • Error monitoring
         ▼
┌─────────────────┐
│  Step 9:        │  Deployment
│  Scheduling     │  • Cron jobs / GitHub Actions
└────────┬────────┘  • Container deployment
         │           • Secret management
         ▼
┌─────────────────┐
│  Step 10:       │  Testing & Maintenance
│  Testing        │  • Unit tests
└─────────────────┘  • Audit logging
                     • Update monitoring
```

---

## Step 1: Read & Obey robots.txt / Legal Constraints ✓ COMPLETE

### Status: ✅ Implemented & Tested

### What Was Built:
- **`src/robots_checker.py`** - Full-featured robots.txt parser
- **`examples/check_robots.py`** - Working demonstrations
- **`config/sites.yaml`** - Target site configuration

### How It Works:

```python
from src.robots_checker import RobotsChecker

# Initialize checker with your bot identification
checker = RobotsChecker(user_agent="HealthDataBot/1.0")

# Check if URL is allowed
url = "https://www.epid.gov.lk/news"
if checker.can_fetch(url):
    # Get recommended delay
    delay = checker.get_crawl_delay(url)
    print(f"✓ Can crawl! Wait {delay or 1.5}s between requests")
else:
    print("✗ Blocked by robots.txt - skip this URL")
```

### Key Features:
- ✅ Fetches robots.txt from any host
- ✅ Parses User-agent rules (respects wildcards)
- ✅ Extracts Crawl-delay directives
- ✅ Caches robots.txt (1 hour TTL)
- ✅ Batch URL validation
- ✅ Full error handling

### Testing:
```bash
python examples/check_robots.py
```

**Results:** Successfully validated Sri Lanka health ministry sites:
- `epid.gov.lk` - ✓ All paths allowed
- `health.gov.lk` - ✓ Most paths allowed
- `lrh.health.gov.lk` - ✓ Pending test

### Legal Compliance Checklist:
- ✅ Always check robots.txt first
- ✅ Respect Crawl-delay directives
- ✅ Proper User-Agent identification
- ✅ Cache to minimize server load
- ✅ Log all checks for audit

---

## Step 2: Plan What to Scrape (Select Pages & Fields) ⏳ IN PROGRESS

### Goal:
Create a systematic approach to discover what content exists on target sites and define exactly what data to extract.

### What We'll Build:

#### 2.1 Sitemap Discovery (`src/sitemap_parser.py`)
```python
class SitemapParser:
    """
    Fetches and parses XML sitemaps to discover URLs.
    """
    def fetch_sitemap(self, base_url: str) -> list[str]
    def parse_sitemap_index(self, sitemap_url: str) -> list[str]
    def get_all_urls(self, base_url: str) -> list[dict]
```

**Features:**
- Fetch `/sitemap.xml` and sitemap index files
- Parse nested sitemaps recursively
- Extract URLs with metadata (lastmod, priority)
- Filter by URL patterns (e.g., `/news/*`, `/press-releases/*`)
- Respect robots.txt sitemap directives

**Usage:**
```python
from src.sitemap_parser import SitemapParser

parser = SitemapParser()
urls = parser.get_all_urls("https://www.epid.gov.lk")
news_urls = [u for u in urls if '/news' in u['loc']]
print(f"Found {len(news_urls)} news articles")
```

#### 2.2 Content Structure Analyzer (`src/content_analyzer.py`)
```python
class ContentAnalyzer:
    """
    Analyzes page structure to identify extractable fields.
    """
    def analyze_page(self, url: str) -> dict
    def find_common_patterns(self, urls: list[str]) -> dict
    def suggest_selectors(self, url: str) -> dict
```

**Features:**
- Fetch sample pages from target site
- Identify common HTML patterns (CSS selectors, XPath)
- Detect content fields: title, date, author, body, attachments
- Find pagination patterns
- Suggest extraction rules

**Usage:**
```python
from src.content_analyzer import ContentAnalyzer

analyzer = ContentAnalyzer()
structure = analyzer.analyze_page("https://www.epid.gov.lk/news/latest")

print(f"Title selector: {structure['title']['selector']}")
print(f"Date selector: {structure['date']['selector']}")
print(f"Body selector: {structure['body']['selector']}")
```

#### 2.3 Scraping Plan Generator (`src/plan_generator.py`)
```python
class PlanGenerator:
    """
    Creates detailed scraping specifications.
    """
    def create_plan(self, site_config: dict) -> dict
    def validate_plan(self, plan: dict) -> bool
    def export_plan(self, plan: dict, format: str = 'yaml')
```

**Output: Scraping Plan Specification**
```yaml
site: epid.gov.lk
name: "Epidemiology Unit Sri Lanka"
base_url: "https://www.epid.gov.lk"

discovery:
  sitemap: "https://www.epid.gov.lk/sitemap.xml"
  seed_urls:
    - "https://www.epid.gov.lk/news"
    - "https://www.epid.gov.lk/web/index.php?option=com_content&view=category&id=18"
  
url_patterns:
  include:
    - "/news/*"
    - "/web/index.php?option=com_content&view=article*"
  exclude:
    - "/admin/*"
    - "/user/*"
    - "*?format=pdf"  # Skip PDF versions, get HTML

crawl_settings:
  max_depth: 3
  follow_pagination: true
  crawl_delay: 1.5  # seconds
  max_concurrent: 3
  timeout: 30
  render_js: false  # Set true if pages need JavaScript

extraction_rules:
  title:
    selector: "h1.article-title, .page-header h1"
    required: true
  
  published_date:
    selector: "time.article-date, .date-published"
    format: "%Y-%m-%d"
    required: true
  
  author:
    selector: ".article-author, .byline"
    required: false
  
  body:
    selector: ".article-content, .entry-content"
    required: true
    clean: true  # Strip HTML, keep markdown
  
  attachments:
    selector: "a[href$='.pdf'], a[href$='.doc']"
    extract: "href"
    required: false
  
  category:
    selector: ".category-name, .article-category"
    required: false

normalization:
  date_format: "ISO8601"
  timezone: "Asia/Colombo"
  dedupe_by: "canonical_url"
  strip_params: ["utm_source", "utm_medium", "fbclid"]

output_schema:
  source: "epid.gov.lk"
  url: "string"
  canonical_url: "string"
  title: "string"
  published_at: "timestamp"
  author: "string|null"
  body_md: "text"
  body_html: "text"
  attachments: "jsonb"
  category: "string|null"
  crawl_ts: "timestamp"
  checksum: "string"
```

### Implementation Steps:

**2.1: Sitemap Parser**
```bash
# Install dependencies
pip install requests lxml beautifulsoup4

# Create module
touch src/sitemap_parser.py

# Test with example
python examples/discover_content.py --site epid.gov.lk
```

**2.2: Content Analyzer**
```bash
# Install analysis tools
pip install requests beautifulsoup4 lxml cssselect

# Create analyzer
touch src/content_analyzer.py

# Analyze sample pages
python examples/analyze_structure.py --url https://www.epid.gov.lk/news/latest
```

**2.3: Generate Plans**
```bash
# Create plan generator
touch src/plan_generator.py

# Generate plans for all sites
python examples/generate_plans.py

# Output: config/plans/epid_gov_lk.yaml
#         config/plans/health_gov_lk.yaml
#         config/plans/lrh_health_gov_lk.yaml
```

### Deliverables:
- ✅ Sitemap parser module
- ✅ Content structure analyzer
- ✅ Plan generator
- ✅ Scraping specifications for 3+ sites
- ✅ Example workflow script

### Tips for Success:
- **Favor sitemaps** - Use `/sitemap.xml` to avoid crawling entire site
- **Test on samples** - Analyze 5-10 pages to find patterns
- **Keep it specific** - Target specific content types (news, press releases)
- **Document selectors** - CSS selectors may break; document alternatives
- **Plan for changes** - Websites change; keep specs updateable

---

## Step 3: Prepare Environment & Install Crawl4AI 🔜 NEXT

### Goal:
Set up Crawl4AI for reproducible, production-grade crawling.

### Options:

#### Option A: Docker (Recommended)
```bash
# Pull official image
docker pull unclecode/crawl4ai:latest

# Run container
docker run -d \
  --name crawl4ai \
  -v $(pwd)/config:/app/config \
  -v $(pwd)/output:/app/output \
  unclecode/crawl4ai:latest
```

#### Option B: Local Installation
```bash
# Clone repo
git clone https://github.com/unclecode/crawl4ai.git
cd crawl4ai

# Install dependencies
pip install -e .

# Or use npm if Node.js version
npm install -g crawl4ai
```

### What We'll Build:
- `docker-compose.yml` - Container orchestration
- `crawl4ai_config.yaml` - Crawler configuration
- `scripts/run_crawl.py` - Wrapper script

### Configuration Example:
```yaml
# crawl4ai_config.yaml
crawler:
  name: "health-data-crawler"
  version: "1.0"
  
defaults:
  user_agent: "HealthDataBot/1.0 (+https://yoursite.com/bot)"
  timeout: 30
  max_retries: 3
  delay: 1.5
  respect_robots: true
  
browser:
  headless: true
  javascript: false  # Set true for JS-heavy sites
  viewport: { width: 1920, height: 1080 }
  
storage:
  output_dir: "./output"
  format: "json"  # json, markdown, html
  dedupe: true
```

---

## Step 4: Create Crawl4AI Jobs/Rules for Each Site 🔜

### Goal:
Configure Crawl4AI with site-specific rules from Step 2 plans.

### What We'll Build:
- `jobs/epid_gov_lk.json` - Job definition for each site
- `src/crawl_runner.py` - Job orchestration
- `scripts/validate_jobs.py` - Pre-flight checks

### Job Definition Example:
```json
{
  "job_id": "epid-news-crawl",
  "site": "epid.gov.lk",
  "start_urls": [
    "https://www.epid.gov.lk/news"
  ],
  "allowed_domains": ["www.epid.gov.lk"],
  "url_patterns": {
    "include": ["/news/*", "/web/index.php?*view=article*"],
    "exclude": ["/admin/*", "/user/*"]
  },
  "crawler_settings": {
    "max_depth": 3,
    "max_pages": 500,
    "delay": 1.5,
    "concurrent_requests": 3,
    "respect_robots": true,
    "follow_redirects": true
  },
  "extraction": {
    "title": { "selector": "h1.article-title" },
    "date": { "selector": "time.article-date", "attr": "datetime" },
    "body": { "selector": ".article-content" }
  },
  "output": {
    "format": "json",
    "path": "./output/epid_news_{timestamp}.json"
  }
}
```

---

## Step 5: Extract & Normalize Data (Transform) 🔜

### Goal:
Convert raw Crawl4AI output into clean, structured JSON.

### What We'll Build:
- `src/transformer.py` - Data normalization engine
- `src/validators.py` - Data quality checks
- `src/deduplicator.py` - Duplicate detection

### Normalization Pipeline:
```python
class DataTransformer:
    def transform(self, raw_data: dict) -> dict:
        """
        1. Extract fields from HTML/Markdown
        2. Clean & normalize text
        3. Parse dates → ISO8601
        4. Generate canonical URLs
        5. Extract attachments
        6. Calculate checksum
        7. Validate schema
        """
        
normalized_data = {
    "source": "epid.gov.lk",
    "url": "https://www.epid.gov.lk/news/article-123",
    "canonical_url": "https://www.epid.gov.lk/news/article-123",
    "title": "COVID-19 Update - November 2025",
    "published_at": "2025-11-21T12:00:00+05:30",
    "author": None,
    "body_md": "Clean markdown content...",
    "body_html": "<p>Clean HTML content...</p>",
    "attachments": [
        {
            "name": "report.pdf",
            "url": "https://www.epid.gov.lk/files/report.pdf",
            "type": "application/pdf"
        }
    ],
    "category": "Health Updates",
    "crawl_ts": "2025-11-21T14:30:00Z",
    "checksum": "sha256:abc123..."
}
```

### Date Normalization:
```python
def normalize_date(date_str: str) -> str:
    """Convert various date formats to ISO8601"""
    formats = [
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%B %d, %Y",
        "%d %B %Y"
    ]
    # Try each format, return ISO8601
    # Add timezone: Asia/Colombo → +05:30
```

---

## Step 6: Create Supabase Project + DB Schema 🔜

### Goal:
Set up Supabase database to store scraped content.

### Setup Steps:
```bash
# 1. Create Supabase project at supabase.com
# 2. Get credentials:
#    - SUPABASE_URL
#    - SUPABASE_SERVICE_ROLE_KEY (keep secret!)

# 3. Install SDK
pip install supabase
```

### Database Schema:
```sql
-- Create main table
CREATE TABLE scraped_health_posts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    
    -- Source identification
    source TEXT NOT NULL,
    url TEXT NOT NULL,
    canonical_url TEXT UNIQUE NOT NULL,
    
    -- Content
    title TEXT NOT NULL,
    published_at TIMESTAMPTZ,
    author TEXT,
    body_md TEXT,
    body_html TEXT,
    
    -- Metadata
    category TEXT,
    attachments JSONB DEFAULT '[]'::jsonb,
    meta JSONB DEFAULT '{}'::jsonb,
    
    -- Tracking
    crawl_ts TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    checksum TEXT,
    
    -- Status
    status TEXT DEFAULT 'active',
    
    -- Indexes
    CONSTRAINT unique_canonical_url UNIQUE (canonical_url)
);

-- Indexes for performance
CREATE INDEX idx_source ON scraped_health_posts(source);
CREATE INDEX idx_published_at ON scraped_health_posts(published_at DESC);
CREATE INDEX idx_crawl_ts ON scraped_health_posts(crawl_ts DESC);
CREATE INDEX idx_category ON scraped_health_posts(category);
CREATE INDEX idx_status ON scraped_health_posts(status);

-- Full text search
CREATE INDEX idx_title_search ON scraped_health_posts 
    USING gin(to_tsvector('english', title));
CREATE INDEX idx_body_search ON scraped_health_posts 
    USING gin(to_tsvector('english', body_md));

-- Audit log table
CREATE TABLE crawl_audit_log (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    job_id TEXT NOT NULL,
    site TEXT NOT NULL,
    started_at TIMESTAMPTZ NOT NULL,
    completed_at TIMESTAMPTZ,
    status TEXT NOT NULL, -- 'running', 'completed', 'failed'
    pages_crawled INT DEFAULT 0,
    pages_inserted INT DEFAULT 0,
    pages_updated INT DEFAULT 0,
    pages_failed INT DEFAULT 0,
    error_message TEXT,
    meta JSONB DEFAULT '{}'::jsonb
);
```

### Row Level Security (Optional):
```sql
-- Enable RLS
ALTER TABLE scraped_health_posts ENABLE ROW LEVEL SECURITY;

-- Public read access
CREATE POLICY "Public read access" 
    ON scraped_health_posts FOR SELECT 
    USING (status = 'active');

-- Service role full access
CREATE POLICY "Service role full access" 
    ON scraped_health_posts 
    USING (auth.role() = 'service_role');
```

---

## Step 7: Wire the Pipeline (Crawl4AI → Transform → Supabase) 🔜

### Goal:
Connect all components into a working pipeline.

### What We'll Build:
- `src/pipeline.py` - Main pipeline orchestrator
- `src/supabase_client.py` - Supabase integration
- `scripts/run_pipeline.py` - CLI runner

### Pipeline Flow:
```python
from src.robots_checker import RobotsChecker
from src.crawl_runner import CrawlRunner
from src.transformer import DataTransformer
from src.supabase_client import SupabaseClient

class Pipeline:
    def __init__(self):
        self.robots_checker = RobotsChecker()
        self.crawler = CrawlRunner()
        self.transformer = DataTransformer()
        self.db = SupabaseClient()
    
    def run(self, site_config: dict):
        # 1. Check robots.txt
        if not self.robots_checker.can_fetch(site_config['base_url']):
            raise Exception("Blocked by robots.txt")
        
        # 2. Run Crawl4AI job
        raw_data = self.crawler.run_job(site_config['job_file'])
        
        # 3. Transform data
        normalized = [
            self.transformer.transform(item) 
            for item in raw_data
        ]
        
        # 4. Upsert to Supabase
        results = self.db.upsert_batch(normalized)
        
        # 5. Log results
        self.db.log_crawl_audit({
            'job_id': site_config['job_id'],
            'pages_crawled': len(raw_data),
            'pages_inserted': results['inserted'],
            'pages_updated': results['updated']
        })
        
        return results
```

### Supabase Client:
```python
from supabase import create_client
import os

class SupabaseClient:
    def __init__(self):
        self.url = os.getenv("SUPABASE_URL")
        self.key = os.getenv("SUPABASE_SERVICE_ROLE")
        self.client = create_client(self.url, self.key)
    
    def upsert_item(self, item: dict) -> dict:
        """Upsert single item by canonical_url"""
        res = self.client.table("scraped_health_posts") \
            .upsert(item, on_conflict="canonical_url") \
            .execute()
        return res.data
    
    def upsert_batch(self, items: list[dict]) -> dict:
        """Batch upsert with error handling"""
        inserted = 0
        updated = 0
        failed = 0
        
        for item in items:
            try:
                result = self.upsert_item(item)
                if result.get('inserted'):
                    inserted += 1
                else:
                    updated += 1
            except Exception as e:
                failed += 1
                print(f"Failed to upsert {item['url']}: {e}")
        
        return {
            'inserted': inserted,
            'updated': updated,
            'failed': failed
        }
```

---

## Step 8: Respect Rate Limits, Set Retries & Monitoring 🔜

### Goal:
Production-harden the pipeline with error handling and monitoring.

### What We'll Build:
- `src/rate_limiter.py` - Adaptive rate limiting
- `src/retry_handler.py` - Exponential backoff
- `src/monitoring.py` - Metrics & alerts

### Rate Limiter:
```python
import time
from collections import defaultdict

class RateLimiter:
    def __init__(self):
        self.delays = {}  # host -> delay
        self.last_request = defaultdict(float)
    
    def wait(self, url: str):
        """Wait appropriate time before request"""
        host = urlparse(url).netloc
        delay = self.delays.get(host, 1.5)  # default 1.5s
        
        elapsed = time.time() - self.last_request[host]
        if elapsed < delay:
            time.sleep(delay - elapsed)
        
        self.last_request[host] = time.time()
    
    def set_delay(self, host: str, delay: float):
        """Set delay from robots.txt"""
        self.delays[host] = delay
```

### Retry Handler:
```python
import time
from functools import wraps

def retry_with_backoff(max_retries=3, base_delay=1):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_retries - 1:
                        raise
                    delay = base_delay * (2 ** attempt)
                    print(f"Retry {attempt+1}/{max_retries} after {delay}s")
                    time.sleep(delay)
        return wrapper
    return decorator

@retry_with_backoff(max_retries=3)
def fetch_page(url: str):
    # Your fetch logic
    pass
```

### Monitoring:
```python
class CrawlMetrics:
    def __init__(self):
        self.metrics = {
            'pages_crawled': 0,
            'pages_failed': 0,
            'bytes_downloaded': 0,
            'avg_response_time': 0
        }
    
    def record_success(self, url: str, duration: float, size: int):
        self.metrics['pages_crawled'] += 1
        self.metrics['bytes_downloaded'] += size
        # Update avg response time
    
    def record_failure(self, url: str, error: str):
        self.metrics['pages_failed'] += 1
        # Log to monitoring system
```

---

## Step 9: Schedule & Deploy 🔜

### Goal:
Run pipeline on schedule in production.

### Deployment Options:

#### Option A: Cron Job (Simple)
```bash
# crontab -e
# Run daily at 2 AM
0 2 * * * cd /path/to/crawl4ai && ./venv/bin/python scripts/run_pipeline.py
```

#### Option B: GitHub Actions (CI/CD)
```yaml
# .github/workflows/crawl.yml
name: Daily Health Data Crawl

on:
  schedule:
    - cron: '0 2 * * *'  # 2 AM daily
  workflow_dispatch:  # Manual trigger

jobs:
  crawl:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      
      - name: Install dependencies
        run: pip install -r requirements.txt
      
      - name: Run crawl pipeline
        env:
          SUPABASE_URL: ${{ secrets.SUPABASE_URL }}
          SUPABASE_KEY: ${{ secrets.SUPABASE_SERVICE_ROLE }}
        run: python scripts/run_pipeline.py --all-sites
      
      - name: Upload logs
        uses: actions/upload-artifact@v3
        with:
          name: crawl-logs
          path: logs/
```

#### Option C: Docker + Container Service (Production)
```yaml
# docker-compose.yml
version: '3.8'

services:
  crawler:
    build: .
    environment:
      - SUPABASE_URL=${SUPABASE_URL}
      - SUPABASE_KEY=${SUPABASE_SERVICE_ROLE}
    volumes:
      - ./config:/app/config
      - ./logs:/app/logs
      - ./output:/app/output
    restart: unless-stopped
    
  scheduler:
    image: mcuadros/ofelia:latest
    depends_on:
      - crawler
    command: daemon --config=/etc/ofelia/config.ini
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
      - ./ofelia.ini:/etc/ofelia/config.ini
```

### Secret Management:
```bash
# .env (NEVER commit to git!)
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_ROLE=eyJhbGc...your-secret-key
CRAWLER_USER_AGENT=HealthDataBot/1.0 (+https://yoursite.com)

# Load in scripts
from dotenv import load_dotenv
load_dotenv()
```

---

## Step 10: Test, Iterate, and Keep It Maintainable 🔜

### Goal:
Ensure reliability and long-term maintainability.

### What We'll Build:
- `tests/` - Unit & integration tests
- `docs/` - Maintenance documentation
- `scripts/validate.py` - Pre-deploy validation

### Testing Strategy:
```python
# tests/test_robots_checker.py
def test_robots_checker():
    checker = RobotsChecker()
    assert checker.can_fetch("https://www.epid.gov.lk/news")

# tests/test_transformer.py
def test_date_normalization():
    transformer = DataTransformer()
    result = transformer.normalize_date("21/11/2025")
    assert result == "2025-11-21T00:00:00+05:30"

# tests/test_pipeline.py
def test_full_pipeline():
    # Integration test with sample data
    pass
```

### Maintenance Checklist:
```yaml
weekly:
  - Review crawl logs for errors
  - Check Supabase storage usage
  - Validate data quality (spot check)

monthly:
  - Update seed URLs if sites change
  - Review robots.txt compliance
  - Update extraction selectors if needed
  - Test on staging environment

quarterly:
  - Update dependencies
  - Review Terms of Service for target sites
  - Optimize database indexes
  - Archive old data if needed
```

### Monitoring Dashboard:
Track these metrics:
- ✅ Crawl success rate (>95%)
- ✅ Average pages per crawl
- ✅ Data freshness (last successful crawl)
- ✅ Error rate by site
- ✅ Storage usage
- ✅ API rate limit headroom

---

## Quick Start Guide (After All Steps Complete)

```bash
# 1. Clone and setup
git clone <your-repo>
cd crawl4ai
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. Configure environment
cp .env.example .env
# Edit .env with your Supabase credentials

# 3. Test robots.txt compliance
python examples/check_robots.py

# 4. Generate scraping plans
python examples/generate_plans.py

# 5. Validate setup
python scripts/validate.py

# 6. Run a test crawl (dry run)
python scripts/run_pipeline.py --site epid.gov.lk --dry-run

# 7. Run full pipeline
python scripts/run_pipeline.py --all-sites

# 8. Check results in Supabase
# Visit your Supabase dashboard

# 9. Schedule for production
# Set up cron job or GitHub Actions
```

---

## Technology Stack

**Core:**
- Python 3.10+
- Crawl4AI (web crawler)
- Supabase (PostgreSQL database)

**Libraries:**
- `urllib.robotparser` - robots.txt parsing ✓
- `requests` - HTTP requests
- `beautifulsoup4` - HTML parsing
- `lxml` - XML/HTML processing
- `supabase-py` - Supabase SDK
- `pyyaml` - Config files
- `python-dotenv` - Environment management

**Optional:**
- Docker - Containerization
- GitHub Actions - CI/CD
- Sentry - Error monitoring

---

## Security Best Practices

**Never Commit:**
- ❌ Supabase Service Role keys
- ❌ API credentials
- ❌ `.env` files
- ❌ Database credentials

**Always:**
- ✅ Use environment variables
- ✅ Store secrets in GitHub Secrets (if using Actions)
- ✅ Use `.gitignore` properly ✓
- ✅ Rotate keys periodically
- ✅ Use read-only keys where possible

**Backend Only:**
- ⚠️ Service Role keys ONLY on secure backend
- ⚠️ Never expose in client-side code
- ⚠️ Use Supabase RLS for client access

---

## Legal & Ethical Compliance

**Required:**
- ✅ Respect robots.txt (Step 1) ✓
- ✅ Identify your bot with User-Agent ✓
- ✅ Respect Crawl-delay directives ✓
- ✅ Review Terms of Service for each site
- ✅ Don't scrape personal data
- ✅ Implement rate limiting
- ✅ Cache and dedupe to reduce load
- ✅ Use conditional requests (If-Modified-Since)
- ✅ Provide contact info in User-Agent
- ✅ Maintain audit logs

**Recommended User-Agent Format:**
```
HealthDataBot/1.0 (+https://yoursite.com/bot; contact@yoursite.com)
```

---

## Troubleshooting Guide

**Issue: robots.txt fetch fails**
- Check SSL certificates
- Verify URL is accessible
- Check network/firewall
- Fallback: err on side of caution

**Issue: Extraction selectors break**
- Websites change structure
- Use multiple fallback selectors
- Implement selector validation
- Log failures for review

**Issue: Rate limiting / IP blocks**
- Increase Crawl-delay
- Reduce concurrency
- Add random jitter to delays
- Use rotating user agents (carefully!)
- Contact site admin if needed

**Issue: Supabase connection fails**
- Check credentials
- Verify network access
- Check rate limits
- Review Supabase status page

---

## Project Structure (Final)

```
crawl4ai/
├── .venv/                      # Virtual environment
├── .git/                       # Git repository
├── .github/
│   └── workflows/
│       └── crawl.yml          # GitHub Actions
├── config/
│   ├── sites.yaml             # Target site configs ✓
│   └── plans/                 # Generated scraping plans
│       ├── epid_gov_lk.yaml
│       ├── health_gov_lk.yaml
│       └── lrh_health_gov_lk.yaml
├── src/
│   ├── __init__.py
│   ├── robots_checker.py      # ✓ Step 1
│   ├── sitemap_parser.py      # Step 2
│   ├── content_analyzer.py    # Step 2
│   ├── plan_generator.py      # Step 2
│   ├── crawl_runner.py        # Step 3-4
│   ├── transformer.py         # Step 5
│   ├── validators.py          # Step 5
│   ├── deduplicator.py        # Step 5
│   ├── supabase_client.py     # Step 6-7
│   ├── pipeline.py            # Step 7
│   ├── rate_limiter.py        # Step 8
│   ├── retry_handler.py       # Step 8
│   └── monitoring.py          # Step 8
├── examples/
│   ├── check_robots.py        # ✓ Step 1 demo
│   ├── discover_content.py    # Step 2 demo
│   ├── analyze_structure.py   # Step 2 demo
│   └── generate_plans.py      # Step 2 demo
├── scripts/
│   ├── run_pipeline.py        # Main runner
│   ├── validate.py            # Pre-deploy checks
│   └── backup_db.py           # Database backup
├── tests/
│   ├── test_robots_checker.py
│   ├── test_transformer.py
│   └── test_pipeline.py
├── jobs/                      # Crawl4AI job definitions
│   ├── epid_gov_lk.json
│   ├── health_gov_lk.json
│   └── lrh_health_gov_lk.json
├── output/                    # Crawl output (gitignored)
├── logs/                      # Log files (gitignored)
├── docs/                      # Documentation
│   └── maintenance.md
├── .env                       # Environment variables (gitignored)
├── .env.example              # Template
├── .gitignore                # ✓
├── README.md                 # ✓ Project overview
├── ROADMAP.md                # ✓ This file
├── STEP1_GUIDE.md            # ✓ Step 1 reference
├── requirements.txt          # ✓ Dependencies
├── docker-compose.yml        # Docker setup
└── Dockerfile                # Container image
```

---

## Progress Tracker

| Step | Status | Completion Date |
|------|--------|----------------|
| 1. Robots.txt Compliance | ✅ Complete | 2025-11-21 |
| 2. Plan What to Scrape | ⏳ In Progress | - |
| 3. Setup Crawl4AI | 🔜 Pending | - |
| 4. Create Crawl Jobs | 🔜 Pending | - |
| 5. Data Transformation | 🔜 Pending | - |
| 6. Supabase Setup | 🔜 Pending | - |
| 7. Wire Pipeline | 🔜 Pending | - |
| 8. Rate Limiting & Monitoring | 🔜 Pending | - |
| 9. Deploy & Schedule | 🔜 Pending | - |
| 10. Testing & Maintenance | 🔜 Pending | - |

---

## Resources & References

**Documentation:**
- Crawl4AI: https://github.com/unclecode/crawl4ai
- Crawl4AI Docs: https://crawl4ai.com/docs
- Supabase: https://supabase.com/docs
- Supabase Python: https://supabase.com/docs/reference/python
- robots.txt: https://www.robotstxt.org/

**Target Sites:**
- Epidemiology Unit: https://www.epid.gov.lk
- Ministry of Health: https://health.gov.lk
- Lady Ridgeway Hospital: https://lrh.health.gov.lk

**Legal & Ethics:**
- robots.txt spec: https://www.robotstxt.org/robotstxt.html
- Web scraping ethics: https://www.scrapehero.com/web-scraping-ethics/
- GDPR compliance: https://gdpr.eu/

---

## Support & Contact

**Issues:** Open an issue on GitHub
**Questions:** See documentation or create discussion
**Security:** Report privately to security@yourproject.com

---

**Last Updated:** November 21, 2025
**Version:** 1.0
**License:** MIT (or your chosen license)
