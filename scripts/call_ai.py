"""Gemini API를 한 번 호출하고 상태 코드와 응답 원문을 출력한다.

키는 환경변수 GEMINI_API_KEY에서만 읽는다. 표준 라이브러리만 사용한다.
"""
import json
import os
import sys
import urllib.error
import urllib.request

MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
PROMPT = "클라우드 서버를 쓰고 나서 정리해야 하는 이유를 한 문장으로 설명해 줘."


def main():
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        print("오류: 환경변수 GEMINI_API_KEY가 없습니다.", file=sys.stderr)
        return 1

    body = {"contents": [{"parts": [{"text": PROMPT}]}]}
    request = urllib.request.Request(
        URL,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": key,
            "User-Agent": "mission3-1/1.0",
        },
        method="POST",
    )

    print("요청 URL:", URL)
    print("요청 본문:", json.dumps(body, ensure_ascii=False))
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            print("상태 코드:", response.status)
            print(response.read().decode("utf-8"))
            return 0
    except urllib.error.HTTPError as error:
        print("상태 코드:", error.code)
        print(error.read().decode("utf-8", errors="replace"))
    except (urllib.error.URLError, TimeoutError) as error:
        print("연결 실패:", error)
    return 1


if __name__ == "__main__":
    sys.exit(main())
