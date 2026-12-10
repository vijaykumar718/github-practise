import os

from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID")
STUDENT_NUMBER = os.getenv("STUDENT_NUMBER")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")

RSS_FEEDS = {
    "The Hindu": "https://www.thehindu.com/news/national/feeder/default.rss",
    "Times of India": "https://timesofindia.indiatimes.com/rssfeedstopstories.cms",
    "BBC News": "http://feeds.bbci.co.uk/news/world/rss.xml",
    "NDTV": "https://feeds.feedburner.com/ndtvnews-top-stories",
}

YOUTUBE_CHANNELS = {
    "GATE Academy": "UC0b5QbX2j9s9X1V6kY0y4XQ",
    "NPTEL": "UCg6P2H0XyY5a3VY5V5V5V5V5",
    "Gate Smashers": "UCJjE6c0Y8b6yX3bV6Z8Z8Z8Z8",
}

NEWS_MAX_AGE_HOURS = 24
DAILY_NEWS_COUNT = 5
