import os
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

DOMAIN = "cyclingstartlist" + ".com"
URL = urljoin(f"https://{DOMAIN}/", "event/TourDownUnder")
STATE_FILE = "startlist_state.txt"
TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

def get_current_text():
    headers = {"User-Agent": "Mozilla/5.0"}
    resp = requests.get(URL, headers=headers, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    lines = [line.strip() for line in soup.get_text().splitlines() if line.strip()]
    return "\n".join(lines)

def send_telegram(msg):
    tg_host = "api." + "telegram" + ".org"
    api_url = urljoin(f"https://{tg_host}/", f"bot{TOKEN}/sendMessage")
    resp = requests.post(api_url, json={"chat_id": CHAT_ID, "text": msg}, timeout=15)
    resp.raise_for_status()

current = get_current_text()

if os.path.exists(STATE_FILE):
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        previous = f.read()
else:
    previous = ""

if current != previous:
    old_set = set(previous.splitlines())
    new_set = set(current.splitlines())
    
    added = sorted(new_set - old_set)
    removed = sorted(old_set - new_set)
    
    if previous != "" and (added or removed):
        msg = "🚴 Aggiornamento Startlist Tour Down Under!\n\n"
        if added:
            msg += "✅ AGGIUNTI:\n" + "\n".join(f"+ {x}" for x in added[:25]) + "\n\n"
        if removed:
            msg += "❌ RIMOSSI:\n" + "\n".join(f"- {x}" for x in removed[:25]) + "\n\n"
        msg += f"🔗 {URL}"
        send_telegram(msg)
        
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        f.write(current)
