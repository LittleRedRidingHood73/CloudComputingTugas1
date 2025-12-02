import time
import os
import threading
import requests
import mysql.connector
from http.server import BaseHTTPRequestHandler, HTTPServer

# Configuration
DB_CONFIG = {
    'user': 'root',
    'password': 'rootpassword',
    'host': 'case4-mysql',
    'database': 'jokes_db',
}

def get_db_connection():
    while True:
        try:
            conn = mysql.connector.connect(**DB_CONFIG)
            return conn
        except mysql.connector.Error as err:
            print(f"Waiting for DB... {err}")
            time.sleep(5)

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS jokes (
            id INT AUTO_INCREMENT PRIMARY KEY,
            joke TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def fetch_jokes_loop():
    while True:
        try:
            response = requests.get('https://api.chucknorris.io/jokes/random')
            if response.status_code == 200:
                joke = response.json().get('value')
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute("INSERT INTO jokes (joke) VALUES (%s)", (joke,))
                conn.commit()
                conn.close()
        except Exception as e:
            print(f"Error fetching joke: {e}")
        try:
            interval = int(os.environ.get('DELAY', 60))
        except ValueError:
            interval = 60
        time.sleep(interval)

class JokeHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT joke, created_at FROM jokes ORDER BY created_at DESC")
            jokes = cursor.fetchall()
            conn.close()

            html = "<html><head><title>Chuck Norris Jokes</title></head><body>"
            html += f"<h1>Chuck Norris Jokes ({os.environ.get('DELAY', 60)} seconds delay)</h1>"
            html += "<ul>"
            for joke in jokes:
                html += f"<li>{joke[0]} <small>({joke[1]})</small></li>"
            html += "</ul></body></html>"
            
            self.wfile.write(html.encode('utf-8'))
        else:
            self.send_error(404)

def run_server():
    server_address = ('', 8000)
    httpd = HTTPServer(server_address, JokeHandler)
    print("Starting server on port 8000...")
    httpd.serve_forever()

if __name__ == '__main__':
    # Give MySQL some time to start up completely
    time.sleep(10)
    init_db()
    
    # Start background thread for fetching jokes
    t = threading.Thread(target=fetch_jokes_loop)
    t.daemon = True
    t.start()
    
    # Start HTTP server
    run_server()
