"""
EDAF20 Database Technology
Lab 3 – Movie Booking System

File: app.py
Author: Alma Orucevic-Alagic
Date: 2026-11-10
Version: 1.0

Description:
Implements the web server and handles requests from the user
interface. Communicates with the database through the Database
class and manages user sessions.

This file is provided and should not be modified.

Run this file to start the EDAF20 Lab 3 web application."
"""
import json
import secrets
import sys
import threading
import webbrowser
from dataclasses import asdict
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from database import Database, _check_database

STATIC = Path(__file__).with_name("static")
FILES = {
    "/": ("index.html", "text/html"),
    "/app.js": ("app.js", "text/javascript"),
    "/style.css": ("style.css", "text/css"),
}
# The browser stores a random token per tab. Only the server connects to MySQL.
sessions = {}
session_lock = threading.Lock()


def field(data, key, limit):
    value = data.get(key, "")
    if not isinstance(value, str) or len(value) > limit:
        raise ValueError("Invalid input.")
    return value


def overview(db, user, movie, day):
    """Build the booking screen using the same API as the lab exercise."""
    movies = db.get_movies()
    if movie not in movies:
        movie = movies[0] if movies else ""
    dates = db.get_dates(movie) if movie else []
    if day not in dates:
        day = dates[0] if dates else ""
    show = db.get_show(movie, day) if day else None
    return dict(user=user, movies=movies, movie=movie, dates=dates, date=day,
                show=asdict(show) if show else None,
                reservations=[asdict(r) for r in db.get_reservations(user)])


def handle_action(action, data, token):
    if action == "/api/logout":
        with session_lock:
            sessions.pop(token, None)
        return 200, {}

    with session_lock:
        user = sessions.get(token)
    if action != "/api/login" and user is None:
        return 401, {"error": "Your session ended. Sign in again."}

    db = Database()
    if not db.open_connection():
        return 503, {"error": "Cannot connect to MySQL. Check the VS Code terminal."}
    try:
        if action == "/api/login":
            user = field(data, "user", 64).strip()
            if not user or not db.login(user):
                return 400, {"error": "Unknown user ID. Try alice, bob or carol."}
            response = overview(db, user, "", "")
            token = secrets.token_urlsafe(24)
            with session_lock:
                sessions[token] = user
            return 200, dict(response, token=token)

        movie = field(data, "movie", 255)
        day = field(data, "date", 10)
        if action == "/api/view":
            return 200, overview(db, user, movie, day)

        if action == "/api/book":
            try:
                valid_date = date.fromisoformat(day).isoformat() == day
            except ValueError:
                valid_date = False
            if not movie or not valid_date:
                return 400, {"error": "Choose a movie and a valid date."}
            try:
                booking = db.book_ticket(user, movie, day)
            except NotImplementedError:
                return 501, {"error": "No ticket booked. Complete book_ticket() in database.py first."}
            if booking is None:
                return 409, {"error": "This screening is sold out or unavailable."}
            return 201, {"number": booking}
        return 404, {"error": "Unknown action."}
    finally:
        db.close_connection()


class Handler(BaseHTTPRequestHandler):
    def send_content(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        # Never serve database.py, passwords or arbitrary local files.
        resource = FILES.get(urlsplit(self.path).path)
        if resource is None:
            self.send_error(404)
            return
        filename, mime = resource
        self.send_content(200, mime, (STATIC / filename).read_bytes())

    def do_POST(self):
        origin = self.headers.get("Origin")
        if origin and origin not in self.server.local_origins:
            self.send_error(403)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not (0 < length <= 8192) or self.headers.get_content_type() != "application/json":
                raise ValueError
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError
            token = self.headers.get("X-Session", "")
            code, result = handle_action(self.path, data, token)
        except ValueError:
            code, result = 400, {"error": "Please check your input."}
        except Exception as error:
            print("Request failed:", error, file=sys.stderr)
            code, result = 500, {"error": "Database request failed. Check the terminal and refresh your reservations."}
        self.send_content(code, "application/json", json.dumps(result).encode("utf-8"))


def main():
    if _check_database():
        sys.exit("Fix the connection or table setup above, then run app.py again.")
    # Ask the OS for a free local port to avoid conflicts with other course apps.
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        url = f"http://127.0.0.1:{server.server_port}"
        server.local_origins = {url, f"http://localhost:{server.server_port}"}
        print(f"Open {url} in your browser. Press Ctrl+C to stop.", flush=True)
        try:
            webbrowser.open(url)
        except webbrowser.Error:
            pass
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("Stopped.")


if __name__ == "__main__":
    main()
