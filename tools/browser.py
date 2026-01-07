from playwright.sync_api import sync_playwright

def search_google(query: str):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(f"https://www.google.com/search?q={query}")
        # Wait for results
        page.wait_for_selector("h3")
        content = page.content()
        browser.close()
        return f"Searched for {query}. Found results."

def open_url(url: str):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto(url)
        content = page.content()
        browser.close()
        return f"Opened {url}, content fetched."

def get_page_text():
    # This is a stub for getting text from current page
    # In a real scenario, we'd keep the browser instance open
    return "This is a placeholder for page text extraction."
