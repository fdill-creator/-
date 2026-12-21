import json
import os
import sys
import time
import uuid
import hmac
import hashlib
import random
import string
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app import AccountGenerator, Config

# ==================== AUTHOR ====================
AUTHOR = "𝑁𝑒𝑐𝑥𝑎𝑎 𝑻𝒆𝒂𝒎"
AUTHOR_TG = "@𝒇4_𝒅𝒊𝒍𝒍𝒛"
BRAND = "𝑁𝑒𝑐𝑥𝑎𝑎𝑻𝒆𝒂𝒎"
DEFAULT_REGION = "ID"

# ==================== API & SECRET ====================
API_HEX_KEY = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
API_SECRET_KEY = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
CLIENT_SECRET = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
APP_ID = 100067

AES_KEY = b"4>!?DMF*4U+:T$.4"
AES_IV = b"tru1*eN!tIC.b}j~"

RELEASE_VER = "OB56"
GAME_VERSION = "1.135.3"
GAME_VERSION_CODE = "2019121489"
UNITY_VERSION = "2018.4.12f1"
GA_SV = "1794926872"

# ==================== ENDPOINTS ====================
URL_GUEST_REGISTER = "https://100067.connect.garena.com/api/v2/oauth/guest:register"
URL_TOKEN_GRANT = "https://100067.connect.garena.com/api/v2/oauth/guest/token:grant"
URL_MAJOR_LOGIN = "https://loginbp.ppmainecoonghj.com/MajorLogin"
URL_MAJOR_REGISTER = "https://loginbp.ppmainecoonghj.com/MajorRegister"
URL_CHOOSE_REGION = "https://loginbp.ppmainecoonghj.com/ChooseRegion"
URL_CHOOSE_NEWBIE = "https://loginbp.ppmainecoonghj.com/ChooseNewbieChoice"
URL_GETLOGIN_DATA = "https://clientbp.ppmainecoonghj.com/GetLoginData"
URL_GETLOGIN_IND = "https://clientbp.freefireind.in/GetLoginData"
URL_PING = "https://loginbp.ppmainecoonghj.com/Ping"

# ==================== REGIONAL ====================
REGION_LANG = {
    "BD": "bn", "IND": "hi", "PK": "ur", "SG": "en", "ID": "id",
    "ME": "ar", "CIS": "ru", "TH": "th", "EU": "en", "US": "en",
    "SAC": "es", "LK": "en", "VN": "vi", "BR": "pt", "NA": "en"
}

REGIONAL_IPS = {
    "BD": ["103.145.210.140", "103.191.178.178", "103.191.179.228", "103.205.180.12", "103.108.144.50"],
    "IND": ["103.212.144.10", "49.36.128.45", "106.51.72.18", "117.211.89.20"],
    "ME": ["178.130.120.15", "82.167.12.33", "212.100.220.14"],
    "SG": ["103.252.112.5", "118.189.15.22", "165.225.112.44"],
    "ID": ["103.10.66.12", "180.252.88.19", "114.124.200.55"],
    "PK": ["110.37.224.15", "182.185.120.25"],
}

USER_AGENTS = [
    "GarenaMSDK/4.0.44(samsung SM-E135F;Android 14;bn;BD;app 1.135.3 2019121489;)",
    "GarenaMSDK/4.0.44(Samsung SM-E135F;Android 14;en;BD;app 1.135.3 2019121489;)",
    "GarenaMSDK/4.0.44(samsung SM-E135F;Android 14;id;ID;app 1.135.3 2019121489;)",
    "GarenaMSDK/4.0.44(Samsung SM-E135F;Android 14;en;ID;app 1.135.3 2019121489;)",
]

DEVICES = [
    ("samsung SM-E135F", "Android OS 14 / API-34 (UP1A.231005.007/E135FXXSEEZE2)", "Mali-G52",
     "OpenGL ES 3.2 v1.r38p1-01bet0-mbs2v41_0.6d20ec041e51b2f2d25dfc265586ebe8"),
]

VERCFG_SIGN = {
    "IND": "1.763c4ba554933976",
    "BD": "1.d730388340c30660",
    "SG": "1.f03abb0051baf3c6",
    "ID": "1.d730388340c30660",
}
DEFAULT_VERCFG_SIGN = "1.d730388340c30660"


def _try_create(region, name):
    """Wrapper create_one dengan return error info."""
    try:
        acc = AccountGenerator.create_one(
            region=region,
            prefix=name,
            active_mode=True,
        )
        if not acc:
            return None, "create_one returned None (register/login gagal)"
        return acc, None
    except Exception as e:
        return None, f"{type(e).__name__}: {e}"


class handler(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")

    def _send_json(self, code, body):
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
            name = qs.get("name", [BRAND])[0] or BRAND
            count_raw = qs.get("count", ["1"])[0]
            debug = qs.get("debug", ["0"])[0] == "1"

            try:
                count = max(1, min(int(count_raw), 5))
            except Exception:
                count = 1

            start = time.time()
            accounts = []
            errors = []

            for i in range(count):
                acc, err = _try_create(region, name)
                if acc:
                    accounts.append({
                        "uid": acc.get("uid"),
                        "password": acc.get("password"),
                        "account_id": acc.get("account_id"),
                        "name": acc.get("Account_name") or acc.get("name"),
                        "region": acc.get("region"),
                        "access_token": acc.get("access_token"),
                        "jwt_token": acc.get("jwt_token"),
                        "status": acc.get("status"),
                        "created": acc.get("created"),
                    })
                else:
                    errors.append(f"[{i+1}] {err}")

            elapsed = round(time.time() - start, 2)
            ok = len(accounts) > 0

            body = {
                "success": ok,
                "status_code": 200 if ok else 400,
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()) + "Z",
                "author": AUTHOR,
                "author_tg": AUTHOR_TG,
                "brand": BRAND,
                "region": region,
                "release_version": RELEASE_VER,
                "game_version": GAME_VERSION,
                "game_version_code": GAME_VERSION_CODE,
                "unity_version": UNITY_VERSION,
                "total_requested": count,
                "total_created": len(accounts),
                "total_failed": count - len(accounts),
                "elapsed_sec": elapsed,
                "accounts": accounts,
            }

            if debug or not ok:
                body["errors"] = errors
                body["debug"] = {
                    "endpoints": {
                        "register": URL_GUEST_REGISTER,
                        "token_grant": URL_TOKEN_GRANT,
                        "major_login": URL_MAJOR_LOGIN,
                        "major_register": URL_MAJOR_REGISTER,
                        "choose_region": URL_CHOOSE_REGION,
                        "choose_newbie": URL_CHOOSE_NEWBIE,
                        "get_login_data": URL_GETLOGIN_DATA,
                        "get_login_data_ind": URL_GETLOGIN_IND,
                        "ping": URL_PING,
                    },
                    "aes_key_len": len(AES_KEY),
                    "aes_iv_len": len(AES_IV),
                    "api_key_prefix": API_HEX_KEY[:16] + "...",
                    "app_id": APP_ID,
                    "regional_ips_id": REGIONAL_IPS.get(region, []),
                    "region_lang": REGION_LANG.get(region, "en"),
                    "vercfg_sign": VERCFG_SIGN.get(region, DEFAULT_VERCFG_SIGN),
                }

            self._send_json(200 if ok else 400, body)

        except Exception as e:
            self._send_json(500, {
                "success": False,
                "status_code": 500,
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime()) + "Z",
                "author": AUTHOR,
                "author_tg": AUTHOR_TG,
                "brand": BRAND,
                "error": f"{type(e).__name__}: {e}",
                "accounts": [],
            })

    def do_POST(self):
        return self.do_GET()
