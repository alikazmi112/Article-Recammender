"""
Configuration for the scraper.
"""

# HTTP Headers - Makes requests look like a real browser
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
}

# Delay between requests (seconds)
MIN_DELAY = 2
MAX_DELAY = 4

# Retry settings
MAX_RETRIES = 3
TIMEOUT = 30

# Output path
OUTPUT_CSV = "data/scrapping_results.csv"
