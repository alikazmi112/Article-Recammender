"""
Medium Article Scraper
Scrapes article data from Medium URLs.
"""

import time
import random
import logging
import csv
import os
from datetime import datetime

import requests
from bs4 import BeautifulSoup

from .config import HEADERS, MIN_DELAY, MAX_DELAY, MAX_RETRIES, TIMEOUT, OUTPUT_CSV
from .utils import clean_text, extract_keywords, parse_claps, parse_reading_time

logger = logging.getLogger(__name__)


def load_urls(file_path):
    """Load URLs from a file (one per line, ignoring comments)."""
    urls = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                urls.append(line)
    return urls


class MediumScraper:
    """Scraper for Medium articles."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(HEADERS)
        self.last_request = 0
    
    def _wait(self):
        """Wait between requests to avoid being blocked."""
        elapsed = time.time() - self.last_request
        delay = random.uniform(MIN_DELAY, MAX_DELAY)
        if elapsed < delay:
            time.sleep(delay - elapsed)
        self.last_request = time.time()
    
    def _fetch(self, url):
        """Fetch page with retries."""
        for attempt in range(MAX_RETRIES):
            try:
                self._wait()
                logger.info(f"Fetching: {url}")
                response = self.session.get(url, timeout=TIMEOUT)
                response.raise_for_status()
                return response.text
            except requests.RequestException as e:
                logger.warning(f"Attempt {attempt + 1} failed: {e}")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(2 ** attempt)
        return None
    
    def _parse(self, url, html):
        """Extract data from HTML."""
        soup = BeautifulSoup(html, 'html.parser')
        
        # Title
        title_el = soup.find('h1')
        title = clean_text(title_el.get_text()) if title_el else ""
        
        # Subtitle
        subtitle_el = soup.find('h2')
        subtitle = clean_text(subtitle_el.get_text()) if subtitle_el else ""
        
        # Full text
        article = soup.find('article')
        if article:
            paragraphs = article.find_all(['p', 'h1', 'h2', 'h3', 'li'])
            full_text = ' '.join(clean_text(p.get_text()) for p in paragraphs)
        else:
            full_text = ""
        
        # Images
        images = soup.find_all('img')
        image_urls = [img.get('src', '') for img in images if img.get('src')]
        
        # External links
        links = soup.find_all('a', href=True)
        ext_links = [a['href'] for a in links if 'medium.com' not in a.get('href', '')]
        
        # Author
        author_el = soup.find('a', {'rel': 'author'})
        author = clean_text(author_el.get_text()) if author_el else ""
        author_url = author_el.get('href', '') if author_el else ""
        if author_url and not author_url.startswith('http'):
            author_url = f"https://medium.com{author_url}"
        
        # Claps
        clap_el = soup.find('button', attrs={'data-testid': 'clap'})
        claps = parse_claps(clap_el.get_text() if clap_el else "0")
        
        # Reading time
        time_el = soup.find('span', attrs={'data-testid': 'storyReadTime'})
        reading_time = parse_reading_time(time_el.get_text() if time_el else "")
        
        # Keywords
        keywords = extract_keywords(f"{title} {subtitle} {full_text}", 10)
        
        return {
            'url': url,
            'title': title,
            'subtitle': subtitle,
            'full_text': full_text[:5000],
            'num_images': len(image_urls),
            'image_urls': ';'.join(image_urls[:5]),
            'num_external_links': len(ext_links),
            'author_name': author,
            'author_profile_url': author_url,
            'claps_count': claps,
            'reading_time_minutes': reading_time,
            'keywords': ','.join(keywords),
            'scraped_at': datetime.now().isoformat(),
            'status': 'success'
        }
    
    def scrape_article(self, url):
        """Scrape a single article."""
        html = self._fetch(url)
        
        if not html:
            return {
                'url': url, 'title': '', 'subtitle': '', 'full_text': '',
                'num_images': 0, 'image_urls': '', 'num_external_links': 0,
                'author_name': '', 'author_profile_url': '', 'claps_count': 0,
                'reading_time_minutes': 0, 'keywords': '',
                'scraped_at': datetime.now().isoformat(), 'status': 'failed'
            }
        
        try:
            return self._parse(url, html)
        except Exception as e:
            logger.error(f"Parse error: {e}")
            return {
                'url': url, 'title': '', 'subtitle': '', 'full_text': '',
                'num_images': 0, 'image_urls': '', 'num_external_links': 0,
                'author_name': '', 'author_profile_url': '', 'claps_count': 0,
                'reading_time_minutes': 0, 'keywords': '',
                'scraped_at': datetime.now().isoformat(), 'status': 'error'
            }
    
    def scrape_urls(self, urls):
        """Scrape multiple articles."""
        articles = []
        for i, url in enumerate(urls, 1):
            print(f"Progress: {i}/{len(urls)}")
            logger.info(f"Progress: {i}/{len(urls)}")
            articles.append(self.scrape_article(url))
        
        success = sum(1 for a in articles if a['status'] == 'success')
        logger.info(f"Done: {success}/{len(urls)} successful")
        return articles
    
    def save_to_csv(self, articles, path=None):
        """Save articles to CSV."""
        path = path or OUTPUT_CSV
        os.makedirs(os.path.dirname(path), exist_ok=True)
        
        if articles:
            with open(path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=articles[0].keys())
                writer.writeheader()
                writer.writerows(articles)
        
        logger.info(f"Saved to {path}")
        return path


def load_urls(file_path):
    """Load URLs from text file."""
    urls = []
    with open(file_path, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                urls.append(line)
    return urls
