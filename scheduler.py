"""
scheduler.py — Günlük Veri Çekici
===================================
Her gün saat 07:00'de API'den veri çeker ve cache'e yazar.
Kullanıcı istekleri cache'ten karşılanır → sıfır ekstra API isteği.

Çalıştırmak için:
    cd backend
    python scheduler.py

Arka planda çalıştırmak için (Linux/Mac):
    nohup python scheduler.py &

Windows'ta arka planda:
    pythonw scheduler.py
"""

import schedule
import time
import logging
import os
import sys

# backend/ klasörünü path'e ekle
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [SCHEDULER] %(levelname)s %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("scheduler.log", encoding="utf-8"),
    ]
)

from services.football_api import (
    get_today_matches, get_standings, get_team_form, get_h2h,
    LEAGUES, CURRENT_SEASON
)


def daily_fetch():
    """Günlük toplu veri çekimi — 100 istek bütçesi dahilinde."""
    from datetime import date
    today = date.today().isoformat()
    logging.info(f"=== Günlük çekim başlıyor [{today}] ===")

    request_count = 0

    # 1. BUGÜNKÜ MAÇLAR — 8 lig × 1 istek = 8
    all_fixtures = []
    for key, league in LEAGUES.items():
        try:
            matches = get_today_matches(league["id"])
            all_fixtures.extend(matches)
            request_count += 1
            logging.info(f"  ✓ {league['name']}: {len(matches)} maç")
        except Exception as e:
            logging.error(f"  ✗ {league['name']}: {e}")

    # 2. PUAN TABLOSU — 8 lig × 1 istek = 8
    for key, league in LEAGUES.items():
        try:
            get_standings(league["id"])
            request_count += 1
        except Exception as e:
            logging.error(f"  Standings hatası [{league['name']}]: {e}")

    # 3. H2H — öncelikli 20 maç × 1 istek = 20
    for fix in all_fixtures[:20]:
        try:
            home_id = fix["teams"]["home"]["id"]
            away_id = fix["teams"]["away"]["id"]
            get_h2h(home_id, away_id)
            request_count += 1
        except Exception as e:
            logging.error(f"  H2H hatası: {e}")

    logging.info(f"=== Çekim tamamlandı. Kullanılan istek: {request_count}/100 ===")
    logging.info(f"    Toplam maç: {len(all_fixtures)}")
    return request_count


# İlk çalışmada hemen bir kez çek
logging.info("Scheduler başlatılıyor...")
daily_fetch()

# Her gün 07:00'de çek
schedule.every().day.at("07:00").do(daily_fetch)
logging.info("Zamanlayıcı kuruldu → Her gün 07:00'de çekim yapılacak.")

while True:
    schedule.run_pending()
    time.sleep(60)
