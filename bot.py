import requests
import time

TOKEN = "8674851241:AAF-A011S4B4CcxYsUADjT68s77tNLyJavo"
CHANNEL = "@top10crypto_live"

send_url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

MIN_MARKET_CAP = 2_000_000_000  # فیلتر ارزهای ضعیف

while True:
    try:
        # --- Top coins ---
        coins = requests.get(
            "https://api.coingecko.com/api/v3/coins/markets",
            params={
                "vs_currency": "usd",
                "order": "market_cap_desc",
                "per_page": 20,
                "page": 1,
                "sparkline": False
            }
        ).json()

        # --- Global market ---
        global_data = requests.get(
            "https://api.coingecko.com/api/v3/global"
        ).json()["data"]

        total_market_cap = global_data["total_market_cap"]["usd"]
        btc_dom = global_data["market_cap_percentage"]["btc"]
        eth_dom = global_data["market_cap_percentage"]["eth"]

        # --- USDT dominance ---
        usdt = requests.get(
            "https://api.coingecko.com/api/v3/simple/price",
            params={
                "ids": "tether",
                "vs_currencies": "usd",
                "include_market_cap": "true"
            }
        ).json()

        usdt_mcap = usdt["tether"]["usd_market_cap"]
        usdt_dom = (usdt_mcap / total_market_cap) * 100

        # --- Build message ---
        text = "📊 CRYPTO MARKET LIVE (TOP 10)\n━━━━━━━━━━━━━━\n\n"

        filtered = []
        for c in coins:
            if c["market_cap"] and c["market_cap"] >= MIN_MARKET_CAP:
                filtered.append(c)

        filtered = filtered[:10]

        for i, c in enumerate(filtered):
            symbol = c["symbol"].upper()
            price = c["current_price"]
            change = c.get("price_change_percentage_24h", 0)

            emoji = "🟢" if change > 0 else "🔴"

            text += f"{i+1}. {emoji} {symbol}: ${price:,.2f} ({change:.2f}%)\n"

        text += "\n━━━━━━━━━━━━━━\n"
        text += "📌 MARKET OVERVIEW\n"
        text += f"💰 Total Market Cap: ${total_market_cap:,.0f}\n"
        text += f"₿ BTC Dominance: {btc_dom:.2f}%\n"
        text += f"Ξ ETH Dominance: {eth_dom:.2f}%\n"
        text += f"💵 USDT Dominance: {usdt_dom:.2f}%\n"
        text += "\n⏰ Live update every 1 minute"

        # --- Send message ---
        requests.post(send_url, data={
            "chat_id": CHANNEL,
            "text": text
        })

        print("Sent")

    except Exception as e:
        print("Error:", e)

    time.sleep(60)
