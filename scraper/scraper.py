from datetime import datetime

from app.stages import st1_scrape, st2_insert, st3_select

if __name__ == "__main__":
    now = datetime.now()
    scraped_data = st1_scrape.run()
    st2_insert.run(scraped_data)
    st3_select.run(now)