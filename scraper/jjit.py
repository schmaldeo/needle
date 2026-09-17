import json
from playwright.sync_api import sync_playwright

def scrape_with_selectors():
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path='/usr/bin/chromium-browser')
        page = browser.new_page()
        
        page.route("**/*", lambda route: route.abort() if route.request.resource_type in ["image", "stylesheet", "font", "media"] else route.continue_())

        url = "https://justjoin.it/job-offers/all-locations/devops?experience-levels=mid"
        page.goto(url)

        try:
            page.locator("div#cookiescript_accept").click(timeout=3000)
        except Exception:
            pass

        try:
            page.locator('button[aria-label="Close"]').first.click(timeout=5000)
        except Exception:
            pass

        page.wait_for_timeout(2000)
        
        # Używamy słownika dla automatycznej deduplikacji
        extracted_data = {}
        previous_count = 0
        retries = 0
        
        while True:
            job_cards = page.locator("div#up-offers-list>ul>li").all()
            
            for card in job_cards:
                try:
                    # Dodajemy krótki timeout, bo przy przewijaniu DOM może "zniknąć" w ułamku sekundy
                    url_attr = card.locator("a.offer_list_offer_title_link").get_attribute("href", timeout=500)
                    
                    # W JustJoin czasami linki są względne, więc warto się upewnić
                    full_url = "https://justjoin.it" + url_attr if url_attr.startswith("/") else url_attr

                    extracted_data[full_url] = {
                        "title": card.locator("a.offer_list_offer_title_link").inner_text(timeout=500),
                        "company": card.locator("p.mui-1pc4jlc").inner_text(timeout=500),
                        "url": full_url
                    }
                except Exception:
                    # Ignorujemy błąd, jeśli np. zescrollowaliśmy i element właśnie przestał istnieć
                    continue
            
            # Wciśnięcie PageDown symuluje scrollowanie
            page.keyboard.press("PageDown")
            page.wait_for_timeout(1500)
            
            # Sprawdzenie warunku wyjścia - jeśli od 3 prób nie przybyło unikalnych ofert (koniec strony)
            current_count = len(extracted_data)
            if current_count == previous_count:
                retries += 1
                if retries >= 3:
                    break
            else:
                retries = 0
                
            previous_count = current_count
            
        # Konwertujemy wartości słownika na listę i drukujemy sam czysty JSON dla n8n
        print(json.dumps(list(extracted_data.values())))
        
        browser.close()

scrape_with_selectors()