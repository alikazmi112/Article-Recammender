"""
FastAPI Application
"""

import os
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .routes import router
from .recommender import Recommender
from . import routes

# Paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / 'data'
UI_DIR = PROJECT_ROOT / 'ui'
CSV_PATH = DATA_DIR / 'scrapping_results.csv'


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown."""
    print("\n" + "="*50)
    print("Starting Article Recommender API")
    print("="*50)
    
    # Initialize recommender
    rec = Recommender()
    if CSV_PATH.exists():
        if rec.load(str(CSV_PATH)):
            print(f"Loaded {rec.get_stats()['count']} articles")
        else:
            print("Warning: Failed to load articles")
    else:
        print(f"Warning: CSV not found at {CSV_PATH}")
        print("Run the scraper first to generate data")
    
    # Set up routes
    routes.recommender = rec
    routes.templates = Jinja2Templates(directory=str(UI_DIR / 'templates'))
    
    print("\nServer ready at http://localhost:8000")
    print("="*50 + "\n")
    
    yield
    
    print("Shutting down...")


# Create app
app = FastAPI(
    title="Article Recommender",
    lifespan=lifespan
)

# Static files
static_dir = UI_DIR / 'static'
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Include routes
app.include_router(router)
