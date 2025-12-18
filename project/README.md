# Medium Article Scraper & Recommender

A Python system for scraping Medium articles and providing AI-powered article recommendations using TF-IDF similarity.

## Setup

```bash
pip install -r requirements.txt
```

## Part A: Web Scraping

### 1. Configure URLs
Edit `urls.txt` to add Medium article URLs (one per line):
```
https://medium.com/@author/article-title
https://towardsdatascience.com/another-article
```

### 2. Run Scraper
```bash
cd project
python scraper/run_scraper.py
```

This will:
- Read URLs from `urls.txt`
- Scrape each article with progress display
- Save results to `data/scrapping_results.csv`

### CSV Output Columns
- `url, title, subtitle, full_text`
- `num_images, image_urls, num_external_links`
- `author_name, author_profile_url`
- `claps_count, reading_time_minutes`
- `keywords, scraped_at, status`

## Part B: Article Recommendation API

### 1. Start Server
```bash
cd project
python run.py
```

Output:
```
Starting Article Recommender API
Loaded X articles
Server ready at http://localhost:8000
```

### 2. API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Web UI with search |
| `/api/health` | GET | Health check + stats |
| `/api/articles` | GET | List all articles |
| `/api/recommend` | POST | Get recommendations |

### 3. Test Endpoints

**Health Check:**
```
GET http://localhost:8000/api/health
```
Response:
```json
{
  "status": "ok",
  "loaded": true,
  "count": 10,
  "total_claps": 14445
}
```

**List Articles:**
```
GET http://localhost:8000/api/articles
```

**Get Recommendations (Postman/curl):**
```bash
curl -X POST http://localhost:8000/api/recommend \
  -H "Content-Type: application/json" \
  -d '{"query": "Python web scraping", "top_k": 5}'
```

## Project Structure
```
project/
├── urls.txt              # Input URLs for scraper
├── run.py                # Start the API server
├── requirements.txt      # Python dependencies
├── scraper/
│   ├── run_scraper.py    # Run this to scrape
│   ├── medium_scraper.py # Scraping logic
│   ├── config.py         # Settings
│   └── utils.py          # Helpers
├── api/
│   ├── main.py           # FastAPI app
│   ├── routes.py         # API endpoints
│   └── recommender.py    # TF-IDF engine
├── data/
│   └── scrapping_results.csv  # Scraped data
└── ui/
    ├── templates/index.html
    └── static/
```

## Screenshots Guide

1. **urls.txt** - Show file with Medium URLs
2. **Scraper Terminal** - Run `python scraper/run_scraper.py`
3. **CSV Output** - Open `data/scrapping_results.csv`
4. **Server Startup** - Run `python run.py`
5. **Home Page** - Visit `http://localhost:8000`
6. **Health Check** - Visit `http://localhost:8000/api/health`
7. **Articles List** - Visit `http://localhost:8000/api/articles`
8. **Recommendations** - POST to `/api/recommend` via Postman
