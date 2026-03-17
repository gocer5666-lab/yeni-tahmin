"""
test_api.py — API Bağlantı Testi
==================================
Çalıştır:
    cd backend
    python test_api.py

Her endpoint'i sırayla test eder ve sonuçları gösterir.
"""

import os, sys, json, requests
from dotenv import load_dotenv

load_dotenv()
KEY = os.getenv("APIFOOTBALL_KEY", "")
BASE = "https://v3.football.api-sports.io"
HEADERS = {
    "x-rapidapi-key": KEY,
    "x-rapidapi-host": "v3.football.api-sports.io",
}

def call(endpoint, params=None):
    try:
        r = requests.get(f"{BASE}/{endpoint}", headers=HEADERS, params=params or {}, timeout=10)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        return {"error": str(e)}

def check(label, data, key=None):
    ok = "✅" if (not data.get("error") and (key is None or data.get(key))) else "❌"
    count = len(data.get(key, [])) if key else "—"
    print(f"  {ok} {label}: {count} kayıt")
    if data.get("errors"):
        print(f"     ⚠️  {data['errors']}")

print("\n" + "="*50)
print("  FootballIQ — API Bağlantı Testi")
print("="*50)

if not KEY:
    print("\n❌ APIFOOTBALL_KEY bulunamadı!")
    print("   backend/.env dosyasını kontrol edin.\n")
    sys.exit(1)

print(f"\n  API Key: {KEY[:8]}{'*'*8} (gizlendi)\n")

# 1. Status
print("[ 1 ] Hesap Durumu")
data = call("status")
resp = data.get("response", {})
account = resp.get("account", {})
sub = resp.get("subscription", {})
reqs = resp.get("requests", {})

if resp:
    print(f"  ✅ Bağlantı başarılı!")
    print(f"     Plan: {sub.get('plan', '?')}")
    print(f"     Kalan istek: {reqs.get('current', '?')} / {reqs.get('limit_day', '?')}")
else:
    print(f"  ❌ Bağlantı hatası: {data.get('error', data)}")
    sys.exit(1)

# 2. Bugünkü maçlar
from datetime import date
today = date.today().isoformat()
print(f"\n[ 2 ] Bugünkü Maçlar ({today})")
data = call("fixtures", {"date": today, "season": 2024})
check("fixtures", data, "response")

# 3. Süper Lig maçları
print("\n[ 3 ] Süper Lig Maçları")
data = call("fixtures", {"league": 203, "date": today, "season": 2024})
check("Süper Lig fixtures", data, "response")

# 4. Puan tablosu
print("\n[ 4 ] Puan Tablosu (Süper Lig)")
data = call("standings", {"league": 203, "season": 2024})
check("standings", data, "response")

# 5. Premier League maçları
print("\n[ 5 ] Premier League Maçları")
data = call("fixtures", {"league": 39, "date": today, "season": 2024})
check("Premier League fixtures", data, "response")

print("\n" + "="*50)
print("  Tüm testler tamamlandı!")
print("="*50 + "\n")
