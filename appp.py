import os
import sqlite3
import qrcode
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "secret123"
DB_NAME = "tickets.db"

# Ensure QR code folder exists
os.makedirs("static/qr_codes", exist_ok=True)

# Initialize database
def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        c = conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                event TEXT NOT NULL,
                qr_data TEXT NOT NULL,
                qr_code TEXT NOT NULL
            )
        ''')
        conn.commit()

init_db()

# Home - booking page
@app.route("/", methods=["GET", "POST"])
def book_ticket():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        event = request.form["event"]

        if not name or not email or not event:
            flash("All fields are required!", "error")
            return redirect(url_for("book_ticket"))

        # Create QR code content
        qr_data = f"{name}|{email}|{event}"
        qr_filename = f"{name}_{event}.png".replace(" ", "_")
        qr_path = os.path.join("static/qr_codes", qr_filename)

        # Generate QR code
        img = qrcode.make(qr_data)
        img.save(qr_path)

        # Save booking in database
        with sqlite3.connect(DB_NAME) as conn:
            c = conn.cursor()
            c.execute(
                "INSERT INTO tickets (name, email, event, qr_data, qr_code) VALUES (?, ?, ?, ?, ?)",
                (name, email, event, qr_data, qr_filename)
            )
            conn.commit()

        return render_template("success.html", name=name, event=event, qr_code=qr_filename)

    return render_template("book.html")

# QR code scanning simulation
@app.route("/scan", methods=["GET", "POST"])
def scan_ticket():
    ticket_info = None
    if request.method == "POST":
        code_data = request.form["qr_data"]

        with sqlite3.connect(DB_NAME) as conn:
            c = conn.cursor()
            c.execute("SELECT name, email, event FROM tickets WHERE qr_data = ?", (code_data,))
            ticket_info = c.fetchone()

    return render_template("scan.html", ticket=ticket_info)

if __name__ == "__main__":
    app.run(debug=True)
