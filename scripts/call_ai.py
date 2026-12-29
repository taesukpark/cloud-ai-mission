import json
import os
import urllib.error
import urllib.request

key = os.environ["GEMINI_API_KEY"]
url = ("https://generativelanguage.googleapis.com/v1beta/"
       "models/gemini-3.8-flash:generateContent")
prompt = "클라우드를 한 문장으로 설명해 줘."
body = {"contents": [{"parts": [{"text": prompt}]}]}

request = urllib.request.Request(
    url,
    data=json.dumps(body).encode("utf-8"),
    headers={
        "Content-Type": "application/json",
        "x-goog-api-key": key,
        "User-Agent": "mission3-1/1.0",
    },
)

print("요청:", json.dumps(body, ensure_ascii=False))
try:
    with urllib.request.urlopen(request, timeout=180) as response:
        print("상태 코드:", response.status)
        print(response.read().decode("utf-8"))
except urllib.error.HTTPError as error:
    print("상태 코드:", error.code)
    print(error.read().decode("utf-8"))
