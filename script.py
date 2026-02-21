#!/usr/bin/env python3
import requests
import os
import json
from dotenv import load_dotenv
from bs4 import BeautifulSoup

# 1. Automatically find the folder where THIS script is saved
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 2. Point to the .env file in that same folder
load_dotenv(os.path.join(BASE_DIR, ".env"))

WEBHOOK_URL = os.getenv("WEBHOOK_URL")
STATE_FILE = os.path.join(BASE_DIR, os.getenv("STATE_FILE_NAME", "state.json"))
CONFIG_FILE = os.path.join(BASE_DIR, os.getenv("CONFIG_FILE_NAME", "config.json"))

with open(CONFIG_FILE, "r") as f:
    urls = json.load(f).get("urls", [])

# Load state, default to empty dict if missing
if os.path.exists(STATE_FILE):
    with open(STATE_FILE, "r") as f:
        state = json.load(f)

headers = {"User-Agent": "Mozilla/5.0"}

for url in urls:
    response = requests.get(url, headers=headers, timeout=10)
    soup = BeautifulSoup(response.text, "html.parser")

    # Parse game name and price
    game = soup.find("h2").get_text(strip=True)  # adjust selector as needed
    curr_price = soup.find(
        "div", string="Lowest Price"
    ).find_next("div", class_="info-stats-number").get_text(strip=True)
    curr_price_float = float(curr_price.replace("$", ""))

    last_price = state.get(url)

    if curr_price_float != last_price:
        payload = {
            "embeds": [
                {
                    "title": f"{game} Price Update",
                    "description": f"💰 Lowest Price: **{curr_price}**",
                    "color": 5763719,
                }
            ]
        }
        result = requests.post(WEBHOOK_URL, json=payload)

        if result.status_code == 204:
            state[url] = curr_price_float
        else:
            print(f"Error for {url}:", result.status_code, result.text)

# Save updated state
with open(STATE_FILE, "w") as f:
    json.dump(state, f, indent=2)