from flask import Flask, request, jsonify, render_template
import sqlite3
import requests
from bs4 import BeautifulSoup
app = Flask(__name__) #name is a special python variable which tells Flask where to look for files

def init_db():
    conn = sqlite3.connect('crawler.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS crawl_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT NOT NULL,
            page_title TEXT,
            total_links INTEGER
        )
    ''')
    
    conn.commit()
    conn.close()  #always closes the connection after we are done, to save memory

class WebCrawler:
    def __init__(self, url):
        self.url = url

    def crawl(self):
        try:
            # The fake ID for websites
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            # FIX 1: Passed headers=headers into the request
            response = requests.get(self.url, headers=headers, timeout=5)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')
            title = soup.title.string if soup.title else "No title found"

            # FIX 2: Made "links" lowercase
            links = []
            for link in soup.find_all('a', href=True):
                links.append(link['href'])
                
            return {
                "status": "success",
                "url": self.url,
                "title": title.strip(),
                "total_links": len(links),
                "extracted_links": links[:10]
            }
            
        except requests.exceptions.RequestException as e:
            return {
                "status": "error",
                "message": f"Failed to crawl URL: {str(e)}"
            }
        

# --- Frontend Route ---
@app.route('/')
def home():
    """Serves the frontend HTML page."""
    return render_template('index.html')

@app.route('/api/crawl', methods=['POST'])
def run_crawler():
    """Endpoint that accepts a URL and returns crawled data."""
    # Ensure the user sent JSON data
    data = request.get_json()
    
    if not data or 'url' not in data:
        return jsonify({"error": "Please provide a 'url' in the JSON body"}), 400
        
    target_url = data['url']
    
    # Initializing our OOP class
    crawler = WebCrawler(target_url)
    result = crawler.crawl()
    
    # If successful, save to our SQL database
    if result['status'] == 'success':
        conn = sqlite3.connect('crawler.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO crawl_history (url, page_title, total_links)
            VALUES (?, ?, ?)
        ''', (result['url'], result['title'], result['total_links']))
        conn.commit()
        conn.close()
        
        return jsonify(result), 200
    else:
        return jsonify(result), 400

# --- 4. Database Check Endpoint (Optional)
@app.route('/api/history', methods=['GET'])
def get_history():
    """Endpoint to view all previously crawled URLs from the database."""
    conn = sqlite3.connect('crawler.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM crawl_history')
    rows = cursor.fetchall()
    conn.close()
    
    history = [{"id": row[0], "url": row[1], "title": row[2], "total_links": row[3]} for row in rows]
    return jsonify(history), 200


if __name__ == '__main__':
    init_db() 
    app.run(debug=True)