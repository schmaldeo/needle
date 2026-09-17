import traceback

import json
from playwright.sync_api import sync_playwright

def scrape_with_selectors():
    with sync_playwright() as p:
        # browser = p.chromium.launch()
        browser = p.chromium.launch(executable_path='/usr/bin/chromium-browser')
        page = browser.new_page()
        
        page.route("**/*", lambda route: route.abort() if route.request.resource_type in ["image", "stylesheet", "font", "media"] else route.continue_())

        url = "https://justjoin.it/job-offers/all-locations/devops?experience-levels=mid"
        print(f"Going to {url}")
        page.goto(url)

        # cookie popup
        try:
            selector = "div#cookiescript_accept"
            print(f"Clicking {selector}")
            page.locator(selector).click(timeout=3000)
        except Exception as e:
            print(f"Skipping, {e}")
            pass

        try:
            selector = 'button[aria-label="Close"]'
            print(f"Clicking {selector}")
            page.locator(selector).first.click(timeout=5000)
        except Exception as e:
            print(f"Skipping, {e}")
            pass

        page.wait_for_timeout(2000)
        
        extracted_data = []
        page.screenshot(path="before_pagelocator.png")
        # Pobranie wszystkich bloków z ofertami
        job_cards = page.locator("div#up-offers-list>ul>li").all()
        
        for card in job_cards:
            offer = {
                "title": card.locator("a.offer_list_offer_title_link").inner_text(),
                "company": card.locator("p.mui-1pc4jlc").inner_text(),
                "url": card.locator("a.offer_list_offer_title_link").get_attribute("href")
            }
            extracted_data.append(offer)
            
        # Zwrócenie czystego JSONa na standardowe wyjście (do przechwycenia przez n8n)
        print(json.dumps(extracted_data))
        
        browser.close()

scrape_with_selectors()