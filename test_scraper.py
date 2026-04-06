import requests

TOKEN = "8626288912:AAF7cnRmVwVc-hB52oJbMM5Vk6rzff54H1g" # paste your NEW token after revoking
CHAT_ID = "929505081"

url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

r = requests.post(url, json={
    "chat_id": CHAT_ID,
    "text": "⛽ Test message from Fuel Alert!"
})

print("Status:", r.status_code)
print("Response:", r.json())