from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect("notes.db")
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        user_task = request.form.get("task_input")
        if user_task:
            conn = get_db_connection()
            conn.execute("INSERT INTO tasks (task) VALUES (?)", (user_task,))
            conn.commit()
            conn.close()
        # Redirect with ?saved=1 so the page shows a confirmation message
        return redirect(url_for("home", saved=1))

    # Check if we just saved an item
    is_saved = request.args.get("saved") == "1"
    return render_template("index.html", saved=is_saved)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
