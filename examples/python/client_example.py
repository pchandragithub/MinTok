"""Small MinTok client example.

Run the backend first:
    uvicorn app.main:app --reload
"""

import json
import urllib.request


def main() -> None:
    payload = {
        "messages": [
            {
                "role": "user",
                "content": "Say hello from MinTok",
            }
        ]
    }

    request = urllib.request.Request(
        "http://127.0.0.1:8000/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "X-Request-ID": "python-example-001",
        },
        method="POST",
    )

    with urllib.request.urlopen(request, timeout=60) as response:
        print(response.read().decode("utf-8"))


if __name__ == "__main__":
    main()
