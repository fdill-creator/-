import json
import os
import sys
import time
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

# Tambahin root ke sys.path biar `guest_generator` bisa di-import
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from guest_generator import AccountGenerator

AUTHOR = "Necxaa Team"
AUTHOR_TG = "@f4_dillz"
DEFAULT_REGION = "ID"


class handler(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")

    def _json(self, code, body):
        raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self._cors()
        self.end_headers()
        self.wfile.write(raw)

    def do_OPTIONS(self):
        self.send_response(200)
        self._cors()
        self.end_headers()

    def do_GET(self):
        try:
            url = urlparse(self.path)
            qs = parse_qs(url.query)

            region = (qs.get("region", [DEFAULT_REGION])[0] or DEFAULT_REGION).upper()
            name = qs.get("name", ["NECXAA"])[0] or "NECXAA"
            count_raw = qs.get("count", ["1"])[0]

            try:
                count = max(1, min(int(count_raw), 2))  # max 2 karena Vercel timeout 10s
            except Exception:
                count = 1

            start = time.time()
            accounts = []
            errors = []

            for i in range(count):
                try:
                    acc = AccountGenerator.create_one(
                        region=region,
                        prefix=name,
                        active_mode=True,
                    )
                    if acc:
                        accounts.append({
                            "uid": acc.get("uid"),
                            "password": acc.get("password"),
                            "account_id": acc.get("account_id"),
                            "name": acc.get("name"),
                            "region": acc.get("region"),
                            "jwt_token": acc.get("jwt_token"),
                            "access_token": acc.get("access_token"),
                            "status": acc.get("status"),
                            "level": acc.get("level"),
                            "exp": acc.get("exp"),
                            "created": acc.get("date_created"),
                        })
                    else:
                        errors.append(f"[{i+1}] create_one None")
                except Exception as e:
                    errors.append(f"[{i+1}] {type(e).__name__}: {e}")

            elapsed = round(time.time() - start, 2)
            ok = len(accounts) > 0

            body = {
                "success": ok,
                "status_code": 200 if ok else 400,
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()) + "Z",
                "author": AUTHOR,
                "author_tg": AUTHOR_TG,
                "region": region,
                "release_version": "OB56",
                "total_requested": count,
                "total_created": len(accounts),
                "elapsed_sec": elapsed,
                "accounts": accounts,
            }
            if not ok:
                body["errors"] = errors

            self._json(200 if ok else 400, body)

        except Exception as e:
            self._json(500, {
                "success": False,
                "status_code": 500,
                "author": AUTHOR,
                "author_tg": AUTHOR_TG,
                "error": f"{type(e).__name__}: {e}",
                "accounts": [],
            })

    def do_POST(self):
        return self.do_GET()
