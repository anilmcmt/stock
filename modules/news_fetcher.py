import requests
import feedparser
from datetime import datetime, timedelta
from typing import List, Dict, Any
import re
from bs4 import BeautifulSoup
import os
import openai

class NewsFetcher:
    def __init__(self):
        openai.api_type = "azure"
        openai.api_base = os.getenv("ENDPOINT_URL", "https://vfin.openai.azure.com/")
        openai.api_version = "2025-01-01-preview"
        openai.api_key = os.getenv("AZURE_OPENAI_API_KEY")
        self.deployment = os.getenv("DEPLOYMENT_NAME", "gpt-4.1")
        
        # Indian financial news sources
        self.news_sources = {
            'economic_times': 'https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms',
            'business_standard': 'https://www.business-standard.com/rss/markets-106.rss',
            'moneycontrol': 'https://www.moneycontrol.com/rss/business.xml',
            'livemint': 'https://www.livemint.com/rss/markets',
            'financial_express': 'https://www.financialexpress.com/market/rss'
        }
        
        # Indian stock symbols for news filtering
        self.indian_stocks = [
            "RELIANCE", "TCS", "HDFCBANK", "ICICIBANK", "HINDUNILVR",
            "INFY", "ITC", "SBIN", "BHARTIARTL", "KOTAKBANK",
            "LT", "ASIANPAINT", "AXISBANK", "MARUTI", "SUNPHARMA",
            "ULTRACEMCO", "TITAN", "NESTLEIND", "WIPRO", "TECHM"
        ]
    
    def fetch_rss_feed(self, url: str) -> List[Dict[str, str]]:
        """Fetch and parse RSS feed"""
        try:
            feed = feedparser.parse(url)
            articles = []
            
            for entry in feed.entries[:10]:  # Get latest 10 articles
                # Parse publication date
                pub_date = entry.get('published', '')
                if pub_date:
                    try:
                        parsed_date = datetime.strptime(pub_date, '%a, %d %b %Y %H:%M:%S %z')
                        time_str = parsed_date.strftime('%Y-%m-%d %H:%M')
                    except:
                        time_str = pub_date
                else:
                    time_str = datetime.now().strftime('%Y-%m-%d %H:%M')
                
                article = {
                    'title': entry.get('title', ''),
                    'link': entry.get('link', ''),
                    'summary': entry.get('summary', ''),
                    'published': time_str,
                    'source': feed.feed.get('title', 'Unknown')
                }
                articles.append(article)
            
            return articles
        except Exception as e:
            print(f"Error fetching RSS feed {url}: {e}")
            return []
    
    def get_ai_summary(self, article_text: str, title: str) -> str:
        """Get AI-powered summary and analysis of news article"""
        try:
            prompt = f"""
            Analyze this Indian stock market news article and provide:
            1. A concise summary (2-3 sentences)
            2. Potential impact on Indian stock market
            3. Key stocks that might be affected
            
            Title: {title}
            Content: {article_text[:1000]}...
            
            Focus on actionable insights for Indian stock investors.
            """
            
            response = openai.ChatCompletion.create(
                engine=self.deployment,
                messages=[
                    {"role": "system", "content": "You are an expert Indian stock market analyst. Provide concise, actionable insights from news articles."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=300,
                temperature=0.3
            )
            
            return response.choices[0].message.content
        except Exception as e:
            # Fallback to original summary
            return article_text[:200] + "..." if len(article_text) > 200 else article_text
    
    def extract_impacted_stocks(self, text: str) -> List[str]:
        """Extract stock symbols mentioned in the article"""
        impacted_stocks = []
        text_upper = text.upper()
        
        for stock in self.indian_stocks:
            if stock in text_upper:
                impacted_stocks.append(stock)
        
        # Also look for common company name patterns
        company_patterns = {
            'RELIANCE': ['RELIANCE', 'RIL'],
            'TCS': ['TCS', 'TATA CONSULTANCY'],
            'INFOSYS': ['INFOSYS', 'INFY'],
            'HDFC': ['HDFC'],
            'ICICI': ['ICICI'],
            'BHARTI': ['BHARTI', 'AIRTEL'],
            'ITC': ['ITC'],
            'SBI': ['SBI', 'STATE BANK']
        }
        
        for stock, patterns in company_patterns.items():
            for pattern in patterns:
                if pattern in text_upper and stock not in impacted_stocks:
                    impacted_stocks.append(stock)
        
        return list(set(impacted_stocks))  # Remove duplicates
    
    def categorize_news(self, title: str, summary: str) -> str:
        """Categorize news article"""
        content = (title + " " + summary).lower()
        
        if any(word in content for word in ['policy', 'rbi', 'government', 'budget', 'tax']):
            return 'policy_changes'
        elif any(word in content for word in ['earnings', 'results', 'profit', 'revenue']):
            return 'company_news'
        elif any(word in content for word in ['global', 'us', 'china', 'fed', 'international']):
            return 'global_impact'
        elif any(word in content for word in ['market', 'sensex', 'nifty', 'index']):
            return 'market_updates'
        else:
            return 'general'
    
    def get_market_news(self, category: str = "all", limit: int = 15) -> List[Dict[str, Any]]:
        """Fetch and process latest Indian stock market news"""
        all_articles = []
        
        # Fetch from all sources
        for source_name, rss_url in self.news_sources.items():
            articles = self.fetch_rss_feed(rss_url)
            for article in articles:
                article['source_name'] = source_name
                all_articles.append(article)
        
        # Sort by publication date (most recent first)
        all_articles.sort(key=lambda x: x['published'], reverse=True)
        
        # Process articles
        processed_articles = []
        for article in all_articles[:limit]:
            try:
                # Get AI summary
                ai_summary = self.get_ai_summary(article['summary'], article['title'])
                
                # Extract impacted stocks
                impact_stocks = self.extract_impacted_stocks(article['title'] + " " + article['summary'])
                
                # Categorize news
                news_category = self.categorize_news(article['title'], article['summary'])
                
                # Filter by category if specified
                if category != "all" and category != news_category:
                    continue
                
                processed_article = {
                    'title': article['title'],
                    'summary': ai_summary,
                    'url': article['link'],
                    'time': article['published'],
                    'source': article['source'],
                    'category': news_category,
                    'impact_stocks': impact_stocks,
                    'relevance_score': len(impact_stocks) * 10 + (50 if news_category in ['company_news', 'market_updates'] else 20)
                }
                
                processed_articles.append(processed_article)
                
            except Exception as e:
                print(f"Error processing article: {e}")
                continue
        
        # Sort by relevance score
        processed_articles.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        return processed_articles[:10]  # Return top 10 most relevant articles
    
    def get_stock_specific_news(self, stock_symbol: str) -> List[Dict[str, Any]]:
        """Get news specific to a particular stock"""
        all_news = self.get_market_news(limit=50)
        stock_news = []
        
        stock_upper = stock_symbol.upper()
        
        for article in all_news:
            # Check if stock is mentioned in title, summary, or impact_stocks
            if (stock_upper in article['title'].upper() or 
                stock_upper in article['summary'].upper() or 
                stock_upper in article.get('impact_stocks', [])):
                
                stock_news.append(article)
        
        return stock_news[:5]  # Return top 5 relevant articles
    
    def get_trending_topics(self) -> List[Dict[str, Any]]:
        """Identify trending topics in Indian stock market"""
        all_news = self.get_market_news(limit=30)
        
        # Count keyword frequency
        keyword_count = {}
        trending_topics = []
        
        for article in all_news:
            words = (article['title'] + " " + article['summary']).lower().split()
            for word in words:
                if len(word) > 4 and word not in ['stock', 'market', 'india', 'indian']:  # Filter common words
                    keyword_count[word] = keyword_count.get(word, 0) + 1
        
        # Get top trending keywords
        sorted_keywords = sorted(keyword_count.items(), key=lambda x: x[1], reverse=True)
        
        for keyword, count in sorted_keywords[:5]:
            if count >= 3:  # Only show keywords mentioned at least 3 times
                trending_topics.append({
                    'topic': keyword.title(),
                    'mentions': count,
                    'relevance': 'High' if count >= 5 else 'Medium'
                })
        
        return trending_topics