from flask import Flask, Response
from scraper import main

app = Flask(__name__)

@app.route('/scrape', methods=['POST'])
def scrape():
    scraped_json = main()
    return Response(scraped_json, mimetype='application/json')

if __name__ == '__main__':
    from waitress import serve
    serve(app, host='0.0.0.0', port=5001)
