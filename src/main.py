"""
Main application entry point for the AI News Summarizer.
"""
import asyncio
import logging
from contextlib import asynccontextmanager
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from config import settings
from services.news_fetcher import NewsFetcher
from services.summarizer import NewsSummarizer
from database.db import init_db, get_db
from database.models import ArticleSummary
from utils.logger import setup_logger

# Setup logging
logger = setup_logger(__name__)


class SummaryResponse(BaseModel):
    """Response model for article summaries."""
    id: int
    title: str
    source: str
    url: str
    category: str
    summary: str
    sentiment: Optional[str] = None
    published_at: str
    created_at: str


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management."""
    logger.info("Starting AI News Summarizer...")
    
    # Initialize database
    init_db()
    
    # Start background tasks
    asyncio.create_task(periodic_news_fetch())
    
    yield
    
    logger.info("Shutting down AI News Summarizer...")


# Initialize FastAPI app
app = FastAPI(
    title="AI News Summarizer",
    description="Production-grade news aggregation and summarization system",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
news_fetcher = NewsFetcher()
summarizer = NewsSummarizer()


async def periodic_news_fetch():
    """Background task to periodically fetch and summarize news."""
    while True:
        try:
            logger.info("Starting periodic news fetch...")
            await fetch_and_summarize_news()
            logger.info("Periodic news fetch completed")
        except Exception as e:
            logger.error(f"Error in periodic fetch: {e}")
        
        # Wait for configured interval
        await asyncio.sleep(settings.REFRESH_INTERVAL_MINUTES * 60)


async def fetch_and_summarize_news():
    """Fetch news articles and generate summaries."""
    try:
        # Fetch articles from all sources
        articles = await news_fetcher.fetch_all()
        logger.info(f"Fetched {len(articles)} articles")
        
        # Summarize each article
        db = next(get_db())
        new_summaries = 0
        
        for article in articles:
            # Check if article already exists
            existing = db.query(ArticleSummary).filter_by(url=article['url']).first()
            if existing:
                continue
            
            try:
                # Generate summary
                summary_result = await summarizer.summarize(
                    title=article['title'],
                    content=article['content'],
                    url=article['url']
                )
                
                # Save to database
                db_summary = ArticleSummary(
                    title=article['title'],
                    source=article['source'],
                    url=article['url'],
                    category=article.get('category', 'general'),
                    summary=summary_result['summary'],
                    sentiment=summary_result.get('sentiment'),
                    published_at=article['published_at']
                )
                db.add(db_summary)
                new_summaries += 1
                
            except Exception as e:
                logger.error(f"Error summarizing article {article['url']}: {e}")
                continue
        
        db.commit()
        logger.info(f"Added {new_summaries} new summaries to database")
        
    except Exception as e:
        logger.error(f"Error in fetch_and_summarize_news: {e}")
        raise


@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint."""
    return HealthResponse(status="running", version="1.0.0")


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(status="healthy", version="1.0.0")


@app.get("/api/summaries", response_model=List[SummaryResponse])
async def get_summaries(
    category: Optional[str] = Query(None, description="Filter by category"),
    limit: int = Query(20, ge=1, le=100, description="Number of summaries to return"),
    offset: int = Query(0, ge=0, description="Offset for pagination")
):
    """
    Get article summaries with optional filtering.
    
    Args:
        category: Filter by news category (technology, business, etc.)
        limit: Maximum number of summaries to return
        offset: Pagination offset
    
    Returns:
        List of article summaries
    """
    try:
        db = next(get_db())
        query = db.query(ArticleSummary)
        
        if category:
            query = query.filter(ArticleSummary.category == category)
        
        summaries = query.order_by(
            ArticleSummary.published_at.desc()
        ).limit(limit).offset(offset).all()
        
        return [
            SummaryResponse(
                id=s.id,
                title=s.title,
                source=s.source,
                url=s.url,
                category=s.category,
                summary=s.summary,
                sentiment=s.sentiment,
                published_at=s.published_at.isoformat(),
                created_at=s.created_at.isoformat()
            )
            for s in summaries
        ]
    except Exception as e:
        logger.error(f"Error fetching summaries: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/refresh")
async def trigger_refresh():
    """
    Manually trigger a news refresh.
    
    Returns:
        Status message
    """
    try:
        await fetch_and_summarize_news()
        return {"status": "success", "message": "News refresh completed"}
    except Exception as e:
        logger.error(f"Error during manual refresh: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/categories")
async def get_categories():
    """
    Get list of available news categories.
    
    Returns:
        List of categories
    """
    return {
        "categories": settings.NEWS_CATEGORIES.split(',')
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True,
        log_level=settings.LOG_LEVEL.lower()
    )
