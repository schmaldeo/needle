# jobsearch

## About
This is my personal project that I use to slightly automate a job search by not having to look through hundreds of offers manually.

It works by feeding an LLM a list of job listings, which, with system prompt adjusted for your exact skills, rates how matched the offer is to your profile. Then, the processed data can be displayed in a nice form of GUI.

I open-source it without the crucial component - the **site-specific scrapers** themselves. I only provide the framework. That's because of:
1. Ethical reasons
1. I used local pages, people living in other countries would have to write their own scrapers anyway

You also don't necessarily need a scraper. If a website provides an API - you can use that to get listings. You can read about that more in detail in **usage**.

The rest of the automation, however, is **ready to use**. You only need what's described in **requirements**.

## Screenshots
### GUI homepage
![GUI homepage](screenshots/GUI-overview.png)

### Example of a processed listing displayed in GUI
![GUI listing](screenshots/GUI-offer-1.png)
![GUI listing part 2](screenshots/GUI-offer-2.png)

## Requirements
- **Docker** with **compose** plugin
- **Claude API key** (although you can replace it with any other LLM)
- A bit of **Python** knowledge (for the sake of providing a data source)

## Workflow
The core workflow is:
1. Scraper
    1. Create `Listing` objects (either by scraping websites or getting them in another way)
    1. Insert them into the **common Postgres DB** (with auto deduplication)
    1. Select records based on a condition (default is current run filtered by timestamp)
    1. Return as JSON
1. LLM analysis
    1. System prompt - describes candidate profile (provided by user as Markdown file)
    1. Main prompt - hardcoded *analyse match* prompt
1. Update listings in the **common DB** with the LLM analysis

Other than that, in n8n there are also intermediate steps that slightly transform the data.

## Usage
1. Create a data source (scraper), described below
1. Add candidate profile in the system prompt in `n8n/prompts/system.md`. I suggest leaving the footer as-is.
1. Add your Claude API key in `n8n/credentials/claude`
1. Run `docker compose up -d`

GUI is then accessible on `localhost:15000`, n8n on `localhost:15678`.

### Creating a scraper
Project provides a common `scraper` module. Its exact workflow is described above.
The out-of-the-box version doesn't provide any data sources, you must create them yourself.

To do that you need to create a module in `scraper/pages`, where I also provided a template.

**If possible, prefer an API over a scraper that opens a page and reads HTML.** You can easily create a module that utilises REST API calls.

#### Adding created scraper to config
After creating your own module, you then need to configure the app to use it.

It's done in `scraper/scraper.yaml`. This file is **mounted as a volume** and dynamically reloaded with each request, so you **don't need to rebuild the scraper image with each config modification**.

To add a newly created scraper you need to add an object like the one below to the `page` object.
```yaml
# you're free to use whatever name as long as it's unique
mynewmodule:
   module: listingpage # filename WITHOUT EXTENSION
   base_url: https://listingpage.it/job-offers/milano/devops # propagates as base_url field in the class
```

You can configure the same module multiple times with different URLs, in case you want to e.g. scrape DevOps and backend listings.

**Generally, you want to limit the scope of listings here (don't scrape senior listings if you're a junior)**, as it will:
1. Make the scraper run longer (you need to read description for each listing)
1. Cost you more tokens and make the automation run longer (each listing is processed by the LLM)
1. Make GUI load slower (it's meant to be extremely simple, so it doesn't have lazy-loading implemented, which means selecting more records = more time spent on DB I/O = more waiting)
