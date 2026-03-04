import requests
import sys
import json

def send(query):
    url = "http://localhost:8001/query"
    r = requests.post(url, json={"query": query})
    try:
        r.raise_for_status()
    except Exception:
        print("Error:", r.text)
        return
    print(json.dumps(r.json(), indent=2))


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else input("Query: ")
    send(q)
