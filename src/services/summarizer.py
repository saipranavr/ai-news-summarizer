"""
News summarization service using LangChain and OpenAI.
"""
import logging
from typing import Dict

from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.chains import LLMChain
from textblob import TextBlob

from config import settings

logger = logging.getLogger(__name__)


class NewsSummarizer:
    """Summarizes news articles using LLMs."""
    
    def __init__(self):
        """Initialize the summarizer."""
        self.llm = ChatOpenAI(
            model=settings.LLM_MODEL,
            temperature=settings.TEMPERATURE,
            max_tokens=settings.MAX_TOKENS,
            api_key=settings.OPENAI_API_KEY
        )
        
        # Create summarization prompt
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert news analyst. Your task is to create concise, 
            informative summaries of news articles. Follow these guidelines:
            
            1. Capture the main points and key facts
            2. Maintain objectivity and accuracy
            3. Keep the summary between 2-3 sentences
            4. Focus on what, who, when, where, and why
            5. Avoid speculation or opinion
            
            Provide ONLY the summary, no additional commentary."""),
            ("user", """Article Title: {title}
            
            Article Content: {content}
            
            Summary:""")
        ])
        
        self.chain = self.prompt | self.llm
    
    async def summarize(self, title: str, content: str, url: str) -> Dict:
        """
        Generate a summary for a news article.
        
        Args:
            title: Article title
            content: Article content
            url: Article URL
        
        Returns:
            Dictionary containing summary and metadata
        """
        try:
            # Generate summary using LLM
            response = await self.chain.ainvoke({
                "title": title,
                "content": content[:4000]  # Limit content length
            })
            
            summary = response.content.strip()
            
            # Analyze sentiment
            sentiment = self._analyze_sentiment(summary)
            
            return {
                "summary": summary,
                "sentiment": sentiment,
                "url": url
            }
            
        except Exception as e:
            logger.error(f"Error summarizing article {url}: {e}")
            # Fallback to simple truncation
            return {
                "summary": content[:500] + "..." if len(content) > 500 else content,
                "sentiment": "neutral",
                "url": url
            }
    
    def _analyze_sentiment(self, text: str) -> str:
        """
        Analyze sentiment of text.
        
        Args:
            text: Text to analyze
        
        Returns:
            Sentiment label (positive, negative, neutral)
        """
        try:
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity
            
            if polarity > 0.1:
                return "positive"
            elif polarity < -0.1:
                return "negative"
            else:
                return "neutral"
        except Exception as e:
            logger.error(f"Error analyzing sentiment: {e}")
            return "neutral"
    
    async def batch_summarize(self, articles: list) -> list:
        """
        Summarize multiple articles in batch.
        
        Args:
            articles: List of article dictionaries
        
        Returns:
            List of summaries
        """
        import asyncio
        
        tasks = [
            self.summarize(
                title=article['title'],
                content=article['content'],
                url=article['url']
            )
            for article in articles
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out exceptions
        summaries = []
        for result in results:
            if isinstance(result, dict):
                summaries.append(result)
            else:
                logger.error(f"Error in batch summarization: {result}")
        
        return summaries
