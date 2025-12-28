# 📰 AI News Summarizer

A production-grade news aggregation and summarization system powered by LLMs. Fetches real-time news from multiple sources and generates concise, actionable summaries.

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![LangChain](https://img.shields.io/badge/LangChain-Latest-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🎯 Features

- **Multi-Source Aggregation**: Fetches news from NewsAPI, RSS feeds, and web scraping
- **Intelligent Summarization**: Uses GPT-4/Claude for context-aware summaries
- **Categorization**: Automatic topic classification (Tech, Business, Politics, etc.)
- **Sentiment Analysis**: Analyzes article sentiment and bias
- **Web Interface**: Clean, modern UI for browsing summaries
- **API Endpoints**: RESTful API for programmatic access
- **Caching**: Redis-based caching for improved performance
- **Scheduled Updates**: Automatic news refresh every hour

## 🏗️ Architecture

```
┌─────────────┐
│ News Sources│ (NewsAPI, RSS, Web)
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  Scraper    │ (Async fetch + validation)
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ LLM Pipeline│ (LangChain + GPT-4)
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Storage   │ (SQLite + Redis Cache)
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  Web UI     │ (FastAPI + Modern Frontend)
└─────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- OpenAI API key
- NewsAPI key (free tier available)

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/ai-news-summarizer.git
cd ai-news-summarizer

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env

# Edit .env and add your API keys
# OPENAI_API_KEY=your_key_here
# NEWS_API_KEY=your_key_here
```

### Running the Application

```bash
# Start the backend server
python src/main.py

# In another terminal, start the frontend dev server
cd frontend
npm install
npm run dev
```

Visit `http://localhost:3000` to see the application.

## 📖 Usage

### Web Interface
1. Navigate to the dashboard
2. Select news categories
3. View AI-generated summaries
4. Filter by sentiment, date, or source

### API Usage

```python
import requests

# Get latest summaries
response = requests.get("http://localhost:8000/api/summaries")
summaries = response.json()

# Get summaries for specific category
response = requests.get("http://localhost:8000/api/summaries?category=technology")

# Trigger manual refresh
response = requests.post("http://localhost:8000/api/refresh")
```

## 🛠️ Technical Stack

- **Backend**: FastAPI, Python 3.9+
- **LLM Framework**: LangChain
- **Models**: GPT-4, GPT-3.5-turbo (configurable)
- **Database**: SQLite with SQLAlchemy ORM
- **Caching**: Redis
- **Frontend**: Next.js, React, TailwindCSS
- **Deployment**: Docker, Docker Compose

## 📊 Performance

- **Processing Speed**: ~5 articles/second
- **Summarization**: ~2-3 seconds per article
- **Cache Hit Rate**: >80% for popular sources
- **API Response Time**: <100ms (cached), <3s (fresh)

## 🎨 Screenshots

### Dashboard
![Dashboard](docs/images/dashboard.png)

### Article Summary
![Article](docs/images/article.png)

## 🧪 Testing

```bash
# Run unit tests
pytest tests/

# Run integration tests
pytest tests/integration/

# Run with coverage
pytest --cov=src tests/
```

## 📦 Deployment

### Docker

```bash
# Build and run with Docker Compose
docker-compose up -d

# View logs
docker-compose logs -f
```

### Cloud Deployment

The app is ready for deployment on:
- **Heroku**: One-click deploy button included
- **AWS**: CloudFormation template provided
- **Vercel**: For frontend hosting
- **Railway**: Backend + database

## 🔒 Security

- API keys stored in environment variables
- Rate limiting on all endpoints
- Input validation and sanitization
- CORS properly configured
- SQL injection protection via ORM

## 📈 Monitoring

- Built-in logging with rotating file handlers
- Error tracking with Sentry integration
- Performance metrics with Prometheus
- Health check endpoint: `/health`

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Based on concepts from "Building LLMs for Production" by Louis-François Bouchard
- NewsAPI for news data
- OpenAI for LLM capabilities

## 📧 Contact

For questions or feedback, reach out at: your.email@example.com

---

**Note**: This is a portfolio project demonstrating production-ready LLM application development. For production use, ensure proper API rate limiting and cost management.
