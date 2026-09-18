import json
from playwright.sync_api import sync_playwright

def scrape_with_selectors():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path='/usr/bin/chromium-browser')
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport={'width': 1920, 'height': 1080}
        )
        page = context.new_page()
        
        # page.route("**/*", lambda route: route.abort() if route.request.resource_type in ["image", "stylesheet", "font", "media"] else route.continue_())

        url = "https://nofluffjobs.com/pl/devops?criteria=seniority%3Dmid"
        page.goto(url)

        try:
            # spamming load more button until its not present anymore
            page.locator("button.uc-accept-button").click(timeout=4000)
        except Exception:
            pass

        while True:
            try:
                button = page.locator("button[nfjloadmore]").last
                
                button.wait_for(state="visible", timeout=7000)
                button.scroll_into_view_if_needed(timeout=2000)
                button.click(timeout=3000, force=True)
                
                page.wait_for_timeout(3000)
            except Exception as e:
                break

        page.wait_for_timeout(2000)
        
        # Używamy słownika dla automatycznej deduplikacji
        extracted_data = {}
        
        job_cards = page.locator("a[nfj-postings-item]").all()
        
        for card in job_cards:
            # Dodajemy krótki timeout, bo przy przewijaniu DOM może "zniknąć" w ułamku sekundy
            url_attr = card.get_attribute("href")
            
            # W JustJoin czasami linki są względne, więc warto się upewnić
            full_url = "https://nofluffjobs.com" + url_attr if url_attr.startswith("/") else url_attr

            extracted_data[full_url] = {
                "title": card.locator("h3.posting-title__position").inner_text(timeout=500),
                "company": card.locator("h4.company-name").inner_text(timeout=500),
                "url": full_url
            }
            
        # Konwertujemy wartości słownika na listę i drukujemy sam czysty JSON dla n8n
        print(json.dumps(list(extracted_data.values())))
        
        browser.close()

scrape_with_selectors()