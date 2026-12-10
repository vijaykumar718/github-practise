import requests, os
from dotenv import load_dotenv
load_dotenv('.env')
token = os.getenv('WHATSAPP_TOKEN')
pid = os.getenv('PHONE_NUMBER_ID')
to = os.getenv('STUDENT_NUMBER')
url = f"https://graph.facebook.com/v21.0/{pid}/messages"
headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
data = {"messaging_product": "whatsapp", "to": to, "type": "text", "text": {"body": "TEST GATE Bot working"}}
r = requests.post(url, headers=headers, json=data)
print("STATUS:", r.status_code)
print("RESPONSE:", r.text)
