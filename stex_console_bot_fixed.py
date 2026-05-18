import asyncio
from playwright.async_api import async_playwright
from telegram import Bot

# =========================
# CONFIG
# =========================

BOT_TOKEN = "8987642792:AAHHXQmYloKgOG6dZ3KJaNNHVawqPMiO95g"
GROUP_CHAT_ID = "-1003845354912"

EMAIL = "firojalmamun741@gmail.com"
PASSWORD = "aharejibon"

# Example:
# FILTER_SERVICES = ["POSTPAID", "VGSMS"]

FILTER_SERVICES = [
    "Facebook",
    "WhatsApp"
]

LOGIN_URL = "https://stexsms.com/mauth/login"
CONSOLE_URL = "https://stexsms.com/mdashboard/console"

CHECK_INTERVAL = 10

# =========================
# TELEGRAM
# =========================

bot = Bot(token=BOT_TOKEN)

sent_cache = set()

# =========================
# FORMATTER
# =========================

def build_message(raw_text):

    lines = [line.strip() for line in raw_text.split("\n") if line.strip()]

    service_name = "UNKNOWN"
    number_range = "UNKNOWN"

    for line in lines:

        upper = line.upper()

        if "POSTPAID" in upper:
            service_name = "POSTPAID"

        if any(ch.isdigit() for ch in line):
            if "XXXX" in line.upper():
                number_range = line.strip()

    return f"""✨🔥 NEW RANGE ARRIVED 🔥✨

📞 Range: {number_range}
📱 Service: {service_name}

🖥 Console Feed:
{raw_text}
"""

# =========================
# LOGIN
# =========================

async def login(page):

    print("Opening login page...")

    await page.goto(LOGIN_URL)

    await page.fill('input[type="email"]', EMAIL)
    await page.fill('input[type="password"]', PASSWORD)

    await page.click('button[type="submit"]')

    await page.wait_for_timeout(7000)

    print("Login success")


# =========================
# SCRAPER
# =========================

async def scrape_console(page):

    await page.goto(CONSOLE_URL)

    await page.wait_for_timeout(5000)

    selectors = [
        "div.rounded-2xl",
        "div.border",
        "div.bg-slate-800\\/50",
        "div[class*='rounded']"
    ]

    rows = []

    for selector in selectors:

        try:
            rows = await page.locator(selector).all()

            if rows:
                print(f"Using selector: {selector}")
                break

        except:
            pass

    print(f"Found rows: {len(rows)}")

    for row in rows:

        try:
            text = await row.inner_text()

            if len(text.strip()) < 10:
                continue

            matched = any(
                service.lower() in text.lower()
                for service in FILTER_SERVICES
                if service.strip()
            )

            if not matched:
                continue

            if text in sent_cache:
                continue

            sent_cache.add(text)

            message = build_message(text)

            await bot.send_message(
                chat_id=GROUP_CHAT_ID,
                text=message
            )

            print("Sent new console data")

        except Exception as e:
            print("Row error:", e)


# =========================
# MAIN LOOP
# =========================

async def main():

    async with async_playwright() as p:

        browser = await p.chromium.launch(
            headless=True
        )

        context = await browser.new_context()

        page = await context.new_page()

        await login(page)

        while True:

            try:
                await scrape_console(page)

            except Exception as e:
                print("Loop error:", e)

            await asyncio.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    asyncio.run(main())
