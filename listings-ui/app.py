import os

import bleach
import markdown
import psycopg
from flask import Flask, redirect, render_template, request, url_for
from markupsafe import Markup


app = Flask(__name__)
STATUSES = ("unread", "acknowledged", "applied")
DESCRIPTION_TAGS = (
    "a", "br", "div", "h1", "h2", "h3", "h4", "li", "ol", "p", "strong",
    "em", "span", "ul",
)
DESCRIPTION_ATTRIBUTES = {"a": ["href", "title", "target", "rel"]}
MARKDOWN_TAGS = DESCRIPTION_TAGS + ("blockquote", "code", "pre", "table", "thead", "tbody", "tr", "th", "td")


def get_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "db"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("POSTGRES_DB", "scraper-db"),
        user=os.getenv("POSTGRES_USER", "scraper"),
        password=os.getenv("POSTGRES_PASSWORD", "scrapey"),
    )


@app.template_filter("safe_description")
def safe_description(value):
    if not value:
        return ""
    cleaned = bleach.clean(
        value,
        tags=DESCRIPTION_TAGS,
        attributes=DESCRIPTION_ATTRIBUTES,
        protocols=("http", "https", "mailto"),
        strip=True,
    )
    return Markup(cleaned)


@app.template_filter("safe_markdown")
def safe_markdown(value):
    if not value:
        return ""
    rendered = markdown.markdown(value, extensions=("extra", "sane_lists"))
    cleaned = bleach.clean(
        rendered,
        tags=MARKDOWN_TAGS,
        attributes=DESCRIPTION_ATTRIBUTES,
        protocols=("http", "https", "mailto"),
        strip=True,
    )
    return Markup(cleaned)


@app.get("/")
def index():
    status = request.args.get("status", "all")
    search = request.args.get("q", "").strip()
    filters = []
    values = []

    if status in STATUSES:
        filters.append("application_status = %s")
        values.append(status)
    if search:
        filters.append("(title ILIKE %s OR company ILIKE %s OR description ILIKE %s)")
        pattern = f"%{search}%"
        values.extend((pattern, pattern, pattern))

    query = """
        SELECT *
        FROM listings
    """
    if filters:
        query += " WHERE " + " AND ".join(filters)
    query += " ORDER BY match_score DESC NULLS LAST, created DESC NULLS LAST, title"

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(query, values)
            listings = cursor.fetchall()

    return render_template(
        "index.html",
        listings=listings,
        status=status,
        search=search,
        statuses=STATUSES,
    )


@app.post("/listings/<path:url>/status")
def update_status(url):
    status = request.form.get("status")
    if status not in STATUSES:
        return "Invalid status", 400

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                "UPDATE listings SET application_status = %s WHERE url = %s",
                (status, url),
            )

    return redirect(request.referrer or url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
