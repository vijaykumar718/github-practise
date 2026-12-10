import requests
import os

from dotenv import load_dotenv

load_dotenv('.env')

WHATSAPP_TOKEN = os.getenv('WHATSAPP_TOKEN')
PHONE_NUMBER_ID = os.getenv('PHONE_NUMBER_ID')
STUDENT_NUMBER = os.getenv('STUDENT_NUMBER')


def send_whatsapp(message, recipient=None):
    token = WHATSAPP_TOKEN
    pid = PHONE_NUMBER_ID
    to = recipient or STUDENT_NUMBER
    url = f"https://graph.facebook.com/v21.0/{pid}/messages"
    headers = {"Authorization": f"Bearer {token}"}
    data = {"messaging_product": "whatsapp", "to": to, "type": "text", "text": {"body": message}}
    r = requests.post(url, headers=headers, json=data)
    print("STATUS", r.status_code)
    print("RESPONSE", r.text)
    return r.status_code == 200
