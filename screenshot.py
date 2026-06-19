import os
os.environ["NO_PROXY"] = "localhost,127.0.0.1"
os.environ["no_proxy"] = "localhost,127.0.0.1"

from playwright.sync_api import sync_playwright
import time

CHROME_PATH = "/Users/wangzhenghao/Library/Caches/ms-playwright/chromium-1208/chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing"

def screenshot_page(url, path, wait_ms=2000):
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            executable_path=CHROME_PATH,
            args=['--no-sandbox', '--disable-gpu']
        )
        page = browser.new_page(viewport={"width": 1440, "height": 900})
        page.goto(url)
        page.wait_for_load_state("networkidle")
        time.sleep(wait_ms / 1000)
        page.screenshot(path=path, full_page=True)
        browser.close()
        print(f"Screenshot saved: {path}")

# Screenshot homepage
screenshot_page("http://localhost:3001/", "/Users/wangzhenghao/Downloads/ClaudeCode/news/screenshot_home.png")

# Screenshot articles page
screenshot_page("http://localhost:3001/articles", "/Users/wangzhenghao/Downloads/ClaudeCode/news/screenshot_articles.png")

# Screenshot article detail
screenshot_page("http://localhost:3001/articles/550e8400-e29b-41d4-a716-446655440001", "/Users/wangzhenghao/Downloads/ClaudeCode/news/screenshot_detail.png")

# Screenshot sources page
screenshot_page("http://localhost:3001/sources", "/Users/wangzhenghao/Downloads/ClaudeCode/news/screenshot_sources.png")

print("All screenshots done!")
