import threading, time, json, os
from flask import Flask, jsonify, request
import schedule

from brain import answer_question, summarize
from config import VERIFY_TOKEN, DAILY_NEWS_COUNT, STUDENT_NUMBER
from fetcher import get_latest_news
from whatsapp import send_whatsapp

app = Flask(__name__)

# --- Store last news so bot can explain it later ---
LAST_NEWS_FILE = "last_news.json"

def save_last_news(items):
    try:
        with open(LAST_NEWS_FILE, "w") as f:
            json.dump(items, f)
    except: pass

def load_last_news():
    try:
        with open(LAST_NEWS_FILE) as f:
            return json.load(f)
    except:
        return []

# --- Daily 7 AM Job ---
def daily_job():
    print("Running daily news job...")
    news_items = get_latest_news(limit=DAILY_NEWS_COUNT)
    top_items = news_items[:DAILY_NEWS_COUNT]
    if not top_items:
        send_whatsapp("No fresh GATE news found in the last 24 hours.")
        return
    summaries = []
    send_whatsapp("Good morning! Here are today's top updates for GATE aspirants:")
    for index, item in enumerate(top_items, start=1):
        summary = summarize(item)
        summaries.append(summary)
        message = f"{index}. {summary['title']}\n{summary['summary']}\nSource: {summary['source']}\n{summary['link']}"
        send_whatsapp(message, recipient=STUDENT_NUMBER)
        time.sleep(5)
    save_last_news(summaries)
    print("Daily news job complete.")

def scheduler_loop():
    schedule.every().day.at("07:00").do(daily_job)
    print("Scheduler started for 07:00")
    while True:
        schedule.run_pending()
        time.sleep(30)

# --- Webhook ---
@app.route("/", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "gate-bot"}), 200

@app.route("/webhook", methods=["GET"])
def verify_webhook():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge, 200
    return "Forbidden", 403

@app.route("/webhook", methods=["POST"])
def receive_webhook():
    data = request.get_json(silent=True) or {}
    try:
        entry = data["entry"][0]
        changes = entry["changes"][0]
        value = changes["value"]
        messages = value.get("messages", [])
        if messages:
            message = messages[0]
            sender = message.get("from")
            text = message.get("text", {}).get("body", "")
            if text:
                print(f"Received from {sender}: {text}")
                # Pass last news so it can explain "2nd news"
                reply = answer_question(text, last_news=load_last_news())
                send_whatsapp(reply, recipient=sender)
    except Exception as e:
        print("Webhook error:", e)
    return jsonify({"status": "received"}), 200

# Start scheduler in background thread
threading.Thread(target=scheduler_loop, daemon=True).start()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    @app.route('/daily', methods=['GET'])
def daily_trigger():
    if request.args.get('key') != 'gate123':
        return "Unauthorized", 403
    try:
        from fetcher import get_latest_news, get_youtube_updates
        from brain import summarize
        from whatsapp import send_whatsapp
        import time
        all_news = []
        all_news += get_latest_news()
        all_news += get_youtube_updates()
        all_news = all_news[:5]
        if not all_news:
            send_whatsapp("Good Morning! No new GATE updates in last 24 hours. Keep revising!")
            return "No news", 200
        for item in all_news:
            msg = summarize(item)
            send_whatsapp(msg)
            time.sleep(5)
        return "Sent updates", 200
    except Exception as e:
        return f"Error: {e}", 500
    app.run(host="0.0.0.0", port=port)
