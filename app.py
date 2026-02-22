from fastapi import FastAPI
import requests

app = FastAPI()

@app.get("/")
def home():
    return {"status": "server running"}

@app.get("/test-google")
def test_google():
    try:
        r = requests.get("https://www.google.com", timeout=5)
        return {
            "status_code": r.status_code,
            "ok": r.status_code == 200
        }
    except Exception as e:
        return {"error": str(e)}
