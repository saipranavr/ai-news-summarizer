"""
Database models for the news summarizer.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class ArticleSummary(Base):
    """Model for storing article summaries."""
    
    __tablename__ = "article_summaries"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    source = Column(String(100), nullable=False)
    url = Column(String(1000), unique=True, nullable=False, index=True)
    category = Column(String(50), nullable=False, index=True)
    summary = Column(Text, nullable=False)
    sentiment = Column(String(20))
    published_at = Column(DateTime, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<ArticleSummary(title='{self.title[:50]}...', source='{self.source}')>"
