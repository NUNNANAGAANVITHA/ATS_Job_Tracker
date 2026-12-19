from flask import Flask, render_template
import requests

app = Flask(__name__)

# Helper function using your Day 1 API code
def get_joke():
    url = "https://icanhazdadjoke.com"
    headers = {
        "Accept": "application/json",
        "User-Agent": "Python Joke App (https://github.com)"
    }
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.json()["joke"]
    except requests.exceptions.RequestException:
        return "Could not fetch a joke right now. Please try again!"

# Home route: runs when you open http://127.0.0
@app.route("/")
def home():
    joke_text = get_joke()
    # Sends 'joke_text' into index.html as the variable 'joke'
    return render_template("index.html", joke=joke_text)

if __name__ == "__main__":
    app.run(debug=True)
