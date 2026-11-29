import os

import bleach
import markdown
import psycopg
from flask import Flask, jsonify, redirect, render_template, request, url_for
from markupsafe import Markup
from psycopg.rows import dict_row
from waitress import server


app = Flask(__name__)
STATUSES = ("unread", "acknowledged", "applied")
PAGE_SIZE = 25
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
        row_factory=dict_row,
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


def parse_page():
    try:
        return max(1, int(request.args.get("page", "1")))
    except ValueError:
        return 1


@app.get("/")
def index():
    status = request.args.get("status", "all")
    search = request.args.get("q", "").strip()
    selected_export = request.args.get("export_id", "all")
    page = parse_page()
    filters = []
    values = []

    if status in STATUSES:
        filters.append("l.application_status = %s")
        values.append(status)
    if selected_export != "all":
        try:
            selected_export = int(selected_export)
        except ValueError:
            selected_export = "all"
        else:
            filters.append("l.export_id = %s")
            values.append(selected_export)
    if search:
        filters.append("(l.title ILIKE %s OR l.company ILIKE %s OR l.description ILIKE %s)")
        pattern = f"%{search}%"
        values.extend((pattern, pattern, pattern))

    where = f" WHERE {' AND '.join(filters)}" if filters else ""
    listing_fields = """
        l.title, l.company, l.url, l.description, l.created,
        l.export_id, l.application_status, l.match_score, l.verdict,
        l.skill_overlap, l.gaps, l.red_flags, l.green_flags,
        l.one_line_reasoning, e.start_t AS export_started, e.end_t AS export_finished
    """

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(f"SELECT COUNT(*) AS total FROM listings l{where}", values)
            total = cursor.fetchone()["total"]
            page_count = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
            page = min(page, page_count)
            cursor.execute(
                f"""
                SELECT {listing_fields}
                FROM listings l
                LEFT JOIN exports e ON e.export_id = l.export_id
                {where}
                ORDER BY l.match_score DESC NULLS LAST, l.created DESC NULLS LAST, l.title
                LIMIT %s OFFSET %s
                """,
                [*values, PAGE_SIZE, (page - 1) * PAGE_SIZE],
            )
            listings = cursor.fetchall()
            cursor.execute(
                """
                SELECT e.export_id, e.start_t, e.end_t, COUNT(l.url) AS listing_count
                FROM exports e
                LEFT JOIN listings l ON l.export_id = e.export_id
                GROUP BY e.export_id, e.start_t, e.end_t
                ORDER BY e.start_t DESC NULLS LAST, e.export_id DESC
                """
            )
            exports = cursor.fetchall()

    return render_template(
        "index.html",
        listings=listings,
        status=status,
        search=search,
        export_id=selected_export,
        exports=exports,
        page=page,
        page_count=page_count,
        total=total,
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


@app.post("/api/listings/<path:url>/status")
def update_status_api(url):
    status = request.form.get("status")
    if status not in STATUSES:
        return jsonify(error="Invalid status"), 400

    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE listings
                SET application_status = %s
                WHERE url = %s
                RETURNING url, application_status
                """,
                (status, url),
            )
            listing = cursor.fetchone()

    if listing is None:
        return jsonify(error="Listing not found"), 404
    return jsonify(listing)


if __name__ == "__main__":
    serve(app, host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
