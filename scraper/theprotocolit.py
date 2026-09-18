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
        
        url = "https://theprotocol.it/filtry/devops;sp/mid;p?pageNumber=1"
        page.goto(url)

        # accept cookies
        try:
            page.locator("button[data-test=\"button-acceptAll\"]").click(timeout=4000)
        except Exception:
            pass

        page.wait_for_timeout(2000)
        
        # Używamy słownika dla automatycznej deduplikacji
        extracted_data = {}
        page_num = 1
        while True:
            url = f"https://theprotocol.it/filtry/devops;sp/mid;p?pageNumber={page_num}"
            page.goto(url)
            page.wait_for_timeout(2000)

            job_cards = page.locator('a[data-test="list-item-offer"]').all()
            
            if not job_cards:
                break
                
            for card in job_cards:
                try:
                    url_attr = card.get_attribute("href")
                    full_url = "https://theprotocol.it" + url_attr if url_attr.startswith("/") else url_attr

                    extracted_data[full_url] = {
                        "title": card.locator("h2#offer-title").inner_text(timeout=500),
                        "company": card.locator('div[data-test="text-employerName"]').inner_text(timeout=500),
                        "url": full_url
                    }
                except Exception:
                    continue
            
            # Strona przetworzona, bezwarunkowo zwiększamy numer i ładujemy kolejną
            page_num += 1
            
            
        # Konwertujemy wartości słownika na listę i drukujemy sam czysty JSON dla n8n
        print(json.dumps(list(extracted_data.values())))
        
        browser.close()

scrape_with_selectors()