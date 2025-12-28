"""
News fetching service that aggregates articles from multiple sources.
"""
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict
import logging

import aiohttp
from newsapi import NewsApiClient

from config import settings

logger = logging.getLogger(__name__)


class NewsFetcher:
    """Fetches news articles from multiple sources."""
    
    def __init__(self):
        """Initialize the news fetcher."""
        self.newsapi = NewsApiClient(api_key=settings.NEWS_API_KEY)
        self.categories = settings.NEWS_CATEGORIES.split(',')
    
    async def fetch_all(self) -> List[Dict]:
        """
        Fetch articles from all sources.
        
        Returns:
            List of article dictionaries
        """
        tasks = [
            self.fetch_newsapi(),
            # Can add more sources here (RSS, web scraping, etc.)
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Flatten results and filter out exceptions
        articles = []
        for result in results:
            if isinstance(result, list):
                articles.extend(result)
            elif isinstance(result, Exception):
                logger.error(f"Error fetching from source: {result}")
        
        return articles
    
    async def fetch_newsapi(self) -> List[Dict]:
        """
        Fetch articles from NewsAPI.
        
        Returns:
            List of article dictionaries
        """
        articles = []
        
        try:
            # Calculate date range (last 24 hours)
            to_date = datetime.now()
            from_date = to_date - timedelta(days=1)
            
            for category in self.categories:
                try:
                    # Fetch top headlines for category
                    response = self.newsapi.get_top_headlines(
                        category=category.strip(),
                        language='en',
                        page_size=min(settings.MAX_ARTICLES_PER_FETCH, 100)
                    )
                    
                    if response['status'] == 'ok':
                        for article in response.get('articles', []):
                            # Skip articles without content
                            if not article.get('content') or article.get('content') == '[Removed]':
                                continue
                            
                            articles.append({
                                'title': article['title'],
                                'source': article['source']['name'],
                                'url': article['url'],
                                'content': article['content'] or article.get('description', ''),
                                'category': category,
                                'published_at': datetime.fromisoformat(
                                    article['publishedAt'].replace('Z', '+00:00')
                                )
                            })
                    
                    # Rate limiting
                    await asyncio.sleep(0.5)
                    
                except Exception as e:
                    logger.error(f"Error fetching {category} from NewsAPI: {e}")
                    continue
            
            logger.info(f"Fetched {len(articles)} articles from NewsAPI")
            return articles
            
        except Exception as e:
            logger.error(f"Error in fetch_newsapi: {e}")
            return []
    
    async def fetch_rss_feeds(self) -> List[Dict]:
        """
        Fetch articles from RSS feeds.
        
        Returns:
            List of article dictionaries
        """
        # Placeholder for RSS implementation
        # Can use feedparser library
        return []
    
    async def scrape_web_sources(self) -> List[Dict]:
        """
        Scrape articles from web sources.
        
        Returns:
            List of article dictionaries
        """
        # Placeholder for web scraping implementation
        # Can use BeautifulSoup + aiohttp
        return []
