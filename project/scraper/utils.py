"""
Helper functions for text processing.
"""

import re


def clean_text(text):
    """Remove extra whitespace from text."""
    if not text:
        return ""
    return re.sub(r'\s+', ' ', text).strip()


def extract_keywords(text, max_keywords=10):
    """Extract important keywords from text."""
    
    # Words to ignore
    stop_words = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
        'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
        'could', 'should', 'this', 'that', 'these', 'those', 'i', 'you',
        'he', 'she', 'it', 'we', 'they', 'what', 'which', 'who', 'when',
        'where', 'why', 'how', 'all', 'each', 'every', 'both', 'few', 'more',
        'most', 'other', 'some', 'no', 'not', 'only', 'same', 'so', 'than',
        'too', 'very', 'just', 'also', 'now', 'about', 'your', 'our', 'their',
    }
    
    # Get words (3+ letters)
    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
    
    # Count frequencies
    counts = {}
    for word in words:
        if word not in stop_words:
            counts[word] = counts.get(word, 0) + 1
    
    # Return top keywords
    sorted_words = sorted(counts.items(), key=lambda x: x[1], reverse=True)
    return [word for word, count in sorted_words[:max_keywords]]


def parse_claps(text):
    """Parse clap count (handles 1K, 2.5M etc)."""
    if not text:
        return 0
    
    text = text.strip().upper()
    text = re.sub(r'[^\d.KM]', '', text)
    
    try:
        if 'K' in text:
            return int(float(text.replace('K', '')) * 1000)
        if 'M' in text:
            return int(float(text.replace('M', '')) * 1000000)
        return int(float(text)) if text else 0
    except:
        return 0


def parse_reading_time(text):
    """Extract reading time in minutes."""
    if not text:
        return 0
    match = re.search(r'(\d+)', text)
    return int(match.group(1)) if match else 0
