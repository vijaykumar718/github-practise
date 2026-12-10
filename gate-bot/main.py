import time

import schedule

from brain import summarize
from config import DAILY_NEWS_COUNT, STUDENT_NUMBER
from fetcher import get_latest_news
from whatsapp import send_whatsapp


def daily_job():
    print("Running daily news job...")
    news_items = get_latest_news(limit=DAILY_NEWS_COUNT)
    top_items = news_items[:DAILY_NEWS_COUNT]

    if not top_items:
        send_whatsapp("No fresh GATE news found in the last 24 hours.")
        return

    send_whatsapp("Good morning! Here are today's top updates for GATE aspirants:")

    for index, item in enumerate(top_items, start=1):
        summary = summarize(item)
        message = (
            f"{index}. {summary['title']}\n"
            f"{summary['summary']}\n"
            f"Source: {summary['source']}\n"
            f"{summary['link']}"
        )
        send_whatsapp(message, recipient=STUDENT_NUMBER)
        time.sleep(5)

    print("Daily news job complete.")


def main():
    schedule.every().day.at("07:00").do(daily_job)
    print("GATE bot scheduler started. Daily job set for 07:00.")

    while True:
        schedule.run_pending()
        time.sleep(30)


if __name__ == "__main__":
    main()
