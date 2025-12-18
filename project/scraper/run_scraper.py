"""
Run the scraper from command line.

Usage:
    python run_scraper.py
    OR
    python -m scraper.run_scraper --input urls.txt
"""

import argparse
import logging
import sys
import os

# Add parent directory to path for direct execution
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scraper.medium_scraper import MediumScraper, load_urls


def main():
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s | %(levelname)s | %(message)s',
        datefmt='%H:%M:%S'
    )
    logger = logging.getLogger(__name__)
    
    # Parse arguments
    parser = argparse.ArgumentParser(description='Scrape Medium articles')
    parser.add_argument('--input', '-i', default='urls.txt', help='File with URLs')
    parser.add_argument('--output', '-o', default='data/scrapping_results.csv', help='Output CSV')
    args = parser.parse_args()
    
    print("\n" + "="*50)
    print("Medium Article Scraper")
    print("="*50 + "\n")
    
    # Load URLs
    try:
        urls = load_urls(args.input)
        print(f"Loaded {len(urls)} URLs from {args.input}\n")
    except FileNotFoundError:
        print(f"Error: File not found: {args.input}")
        return 1
    
    if not urls:
        print("No URLs found")
        return 1
    
    # Scrape
    scraper = MediumScraper()
    articles = scraper.scrape_urls(urls)
    scraper.save_to_csv(articles, args.output)
    
    # Summary
    success = sum(1 for a in articles if a['status'] == 'success')
    print("\n" + "="*50)
    print(f"Scraping Complete!")
    print(f"  - Successful: {success}/{len(articles)}")
    print(f"  - Output: {args.output}")
    print("="*50 + "\n")
    return 0


if __name__ == '__main__':
    sys.exit(main())
