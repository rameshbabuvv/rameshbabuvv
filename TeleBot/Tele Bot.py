
import requests
import json
import os
import asyncio
from bs4 import BeautifulSoup
from telegram import Bot
from datetime import datetime

# ================= CONFIG =================

SCRAPER_API_KEY = "a28eb4b7db1a8cdcae8d1f44877b9ab1"
BOT_TOKEN = "8205918303:AAFTCVxTPxjPhuxEE5B6KDNAI3KhvbQ4CAI"
CHAT_ID = -1003524370012
AFFILIATE_TAG = "onlinepickz06-21"

CATEGORY_TAG = "📱 Electronics"
BESTSELLER_URL = "https://www.amazon.in/gp/bestsellers/electronics/"

# ========================================

# ---------- FILE SAFETY ----------

def ensure_files():
    defaults = {
        "products.json": [],
        "posted.json": [],
        "credits.json": {"total": 5000, "used": 0}
    }
    for file, data in defaults.items():
        if not os.path.exists(file):
            with open(file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)

ensure_files()

def load(file):
    with open(file, "r", encoding="utf-8") as f:
        return json.load(f)

def save(file, data):
    with open(file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

# ---------- CREDIT TRACKING ----------

def use_credit(n=1):
    c = load("credits.json")
    c["used"] += n
    save("credits.json", c)

def credits_left():
    c = load("credits.json")
    return c["total"] - c["used"]

# ---------- AMAZON FETCH ----------

def fetch_bestsellers():
    params = {
        "api_key": SCRAPER_API_KEY,
        "url": BESTSELLER_URL,
        "country_code": "in"
    }
    r = requests.get("https://api.scraperapi.com/", params=params, timeout=30)
    use_credit()

    print("🌐 Amazon HTTP:", r.status_code, "| HTML size:", len(r.text))
    return BeautifulSoup(r.text, "html.parser")

def fetch_price(product_url):
    params = {
        "api_key": SCRAPER_API_KEY,
        "url": product_url,
        "country_code": "in"
    }
    r = requests.get("https://api.scraperapi.com/", params=params, timeout=30)
    use_credit()

    soup = BeautifulSoup(r.text, "html.parser")

    price = None
    mrp = None

    price_el = soup.select_one("span.a-price-whole")
    mrp_el = soup.select_one("span.a-text-price span")

    if price_el:
        price = price_el.text.replace(",", "").strip()

    if mrp_el:
        mrp = mrp_el.text.replace("₹", "").replace(",", "").strip()

    return mrp, price

# ---------- BUILD PRODUCT POOL ----------

def build_product_pool():
    soup = fetch_bestsellers()
    items = soup.select("div.zg-grid-general-faceout")

    print(f"🔍 Found {len(items)} bestseller items")

    products = []

    for item in items:
        try:
            link_el = item.select_one("a.a-link-normal")
            img_el = item.select_one("img")

            if not link_el or not img_el:
                continue

            link = "https://www.amazon.in" + link_el["href"]
            if "/dp/" not in link:
                continue

            asin = link.split("/dp/")[1].split("/")[0]

            products.append({
                "asin": asin,
                "title": img_el.get("alt", "Amazon Best Seller"),
                "price": "Check link",
                "old_price": "NA",
                "discount": 0,
                "rating": "Top Seller",
                "reviews": "High",
                "img": img_el["src"],
                "link": f"{link}?tag={AFFILIATE_TAG}",
                "tags": [CATEGORY_TAG, "🏆 Best Seller"]
            })

        except Exception as e:
            print("⚠️ Parse error:", e)

    save("products.json", products)
    print(f"✅ Pool built: {len(products)} products")


# ---------- ROTATION ----------

def get_next_product():
    products = load("products.json")
    posted = set(load("posted.json"))

    for p in products:
        if p["asin"] not in posted:
            return p
    return None

def mark_posted(asin):
    posted = load("posted.json")
    posted.append(asin)
    save("posted.json", posted)

# ---------- TELEGRAM POST (ASYNC SAFE) ----------

async def post_to_telegram(product):
    bot = Bot(BOT_TOKEN)

    # Fetch live price
    mrp, price = fetch_price(product["link"])

    price_text = ""
    if mrp and price:
        price_text = f"❌ ~~₹{mrp}~~\n✅ ₹{price}"
    elif price:
        price_text = f"✅ ₹{price}"
    else:
        price_text = "💰 Check latest price"

    caption = (
        f"{' | '.join(product['tags'])}\n\n"
        f"{product['title'][:90]}…\n\n"
        f"{price_text}\n\n"
        f"🔥 Amazon Best Seller\n\n"
        f"👉 Buy Now:\n{product['link']}"
    )

    try:
        await bot.send_photo(
            chat_id=CHAT_ID,
            photo=product["img"],
            caption=caption,
            parse_mode="Markdown"
        )
        mark_posted(product["asin"])
        print(f"✅ Telegram posted: {product['asin']} at {datetime.now()}")

    except Exception as e:
        print("❌ TELEGRAM ERROR:", e)

# ---------- MAIN ----------

if __name__ == "__main__":
    if not load("products.json"):
        print("🔄 Building product pool...")
        build_product_pool()

    product = get_next_product()
    if product:
        asyncio.run(post_to_telegram(product))
    else:
        print("⚠️ No new products left. Rebuild pool.")
