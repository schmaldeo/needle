from app.stages import st1_scrape, st2_insert

if __name__ == "__main__":
    scraped_data = st1_scrape.run_all_scrapers()
    st2_insert.insert_listings(scraped_data)