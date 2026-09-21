from datetime import datetime, timezone

from app.stages import st1_scrape, st2_insert, st3_select, st4_jsonify

if __name__ == "__main__":
    # stage 1 and 2 are logically coupled together, but decoupled from stage 3 and 4
    now = datetime.now(timezone.utc)
    scraped_data = st1_scrape.run()
    st2_insert.run(scraped_data)

    # same as above
    selected = st3_select.run(now)
    json = st4_jsonify.run(selected)
    print(json)