from google import genai
from google.genai import types

from config import GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)

_MODEL_NAME = "gemini-3.5-flash-lite"

MENTOR_SYSTEM_PROMPT = (
    "You are GATE Mentor, a friendly and knowledgeable assistant for GATE "
    "aspirants. You explain engineering concepts clearly, give exam-oriented "
    "tips, and keep answers concise, structured and accurate."
)


def summarize(news_item):
    """Summarize a single news item in a short, exam-useful format."""
    title = news_item.get("title", "")
    source = news_item.get("source", "")
    link = news_item.get("link", "")
    body = news_item.get("summary", "") or news_item.get("description", "")

    prompt = (
        f"Summarize the following news item in 2-3 sentences for a GATE "
        f"aspirant. Then add one line explaining why it matters.\n\n"
        f"Title: {title}\n"
        f"Source: {source}\n"
        f"Content: {body}\n"
        f"Link: {link}"
    )

    try:
        response = client.models.generate_content(
            model=_MODEL_NAME,
            contents=prompt,
        )
        summary = response.text.strip()
    except Exception as exc:
        summary = f"{title} ({source}). Summary unavailable: {exc}"

    return {
        "title": title,
        "source": source,
        "link": link,
        "summary": summary,
    }


def answer_question(question, last_news=None):
    """Answer a user's question using the GATE Mentor persona."""
    if not question or not question.strip():
        return "Please ask a question and I'll help you prepare for GATE."

    context = ""
    if last_news:
        context = "Today's news sent earlier:\n"
        for i, n in enumerate(last_news, 1):
            context += f"{i}. {n.get('title')}: {n.get('summary')} Link: {n.get('link')}\n"
        context += "\nIf user says 'explain 1st/2nd news' or 'what is that news', use this context to explain in detail.\n\n"
    prompt = f"{context}Student question: {question.strip()}"

    try:
        response = client.models.generate_content(
            model=_MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=MENTOR_SYSTEM_PROMPT,
            ),
        )
        return response.text.strip()
    except Exception as exc:
        return f"Sorry, I couldn't generate an answer right now ({exc})."
