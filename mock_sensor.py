import random
import time

import requests

URL = "http://127.0.0.1:8080/update_sensors"
NAMES = ["张三", "李四", "王五", "未知"]


def main() -> None:
    while True:
        payload = {
            "name": random.choice(NAMES),
            "confidence": round(random.uniform(0.7, 0.99), 4),
            "timestamp": int(time.time()),
        }
        try:
            resp = requests.post(URL, json=payload, timeout=10)
            resp.raise_for_status()
            print(f"[ok] {payload} -> {resp.status_code} {resp.text[:200]}")
        except requests.RequestException as e:
            print(f"[err] {payload} -> {e}")
        time.sleep(3)


if __name__ == "__main__":
    main()
