import requests

url = "https://icanhazdadjoke.com/"
headers = {
    "Accept": "application/json",
    "User-Agent": "Python Joke Starter (https://github.com)"
}

try:
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()
    
    data = response.json()
    print("Joke:", data["joke"])

except requests.exceptions.RequestException as e:
    print("Error fetching joke:", e)
