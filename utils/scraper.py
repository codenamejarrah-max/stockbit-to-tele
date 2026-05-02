import requests
import time
from bs4 import BeautifulSoup
import os
from dotenv import load_dotenv

load_dotenv()

def get_stockbit_news():
    """
    Fetches the latest news from Stockbit Snips.
    """
    url = "https://snips.stockbit.com/snips-terbaru/"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # User specified: <h1 data-content-field="title" class="entry-title">
        title_tag = soup.find('h1', class_='entry-title')
        if not title_tag:
            title_tag = soup.select_one('h1.entry-title, h2.entry-title')

        if title_tag:
            title = title_tag.get_text(strip=True)
            link_tag = title_tag.find('a') or title_tag.find_parent('a')
            
            if not link_tag:
                parent_article = title_tag.find_parent('article')
                if parent_article:
                    link_tag = parent_article.find('a', string=lambda t: t and 'Read More' in t) or parent_article.find('a')
            
            link = link_tag['href'] if link_tag else None
            if link and not link.startswith('http'):
                link = "https://snips.stockbit.com" + link
                
            return {"title": title, "link": link, "source": "Stockbit"}
    except Exception as e:
        pass
    return None

def get_article_content(url):
    """
    Extracts text from HTML depending on the URL.
    """
    if not url:
        return ""
        
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        content_div = soup.find('div', class_='entry-content') or soup.find('div', class_='sqs-block-content')
        if content_div:
            return content_div.get_text(separator='\n', strip=True)
            
        paragraphs = soup.find_all('p')
        return "\n".join([p.get_text(strip=True) for p in paragraphs if len(p.get_text()) > 50])
        
    except Exception as e:
        print(f"Error fetching article content: {e}")
    return ""

