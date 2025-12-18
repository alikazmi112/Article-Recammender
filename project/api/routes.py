"""
API Routes
"""

from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter()

# Will be set by main.py
recommender = None
templates = None


# Request/Response models
class RecommendRequest(BaseModel):
    query: str
    top_k: int = 10


class RecommendResponse(BaseModel):
    success: bool
    count: int
    recommendations: List[dict]


# Routes
@router.get("/favicon.ico")
async def favicon():
    """Return empty favicon to prevent 404."""
    # Simple 1x1 transparent ICO
    return Response(content=b'', media_type="image/x-icon")


@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Serve the web UI."""
    stats = recommender.get_stats() if recommender else {'loaded': False}
    return templates.TemplateResponse("index.html", {
        "request": request,
        "stats": stats
    })


@router.post("/api/recommend")
async def get_recommendations(req: RecommendRequest):
    """Get article recommendations."""
    if not recommender or not recommender.is_loaded:
        raise HTTPException(status_code=503, detail="Not ready")
    
    results = recommender.recommend(req.query, req.top_k)
    
    return {
        "success": True,
        "count": len(results),
        "recommendations": results
    }


@router.get("/api/articles")
async def list_articles():
    """List all articles."""
    if not recommender or not recommender.is_loaded:
        raise HTTPException(status_code=503, detail="Not ready")
    
    articles = recommender.get_all_articles()
    return {"success": True, "count": len(articles), "articles": articles}


@router.get("/api/health")
async def health():
    """Health check."""
    stats = recommender.get_stats() if recommender else {'loaded': False}
    return {"status": "ok", **stats}
