"""Daily contractor snapshots. Only encrypted history leaves the runner."""
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from tracker import encrypt, decrypt, load, save

BOOK = "1Oq6AV99TJu9BT2U3UPSdipOsdtWTvSHyjYlAi41W5Os"
CLINICS = ["СТОМАТОЛОГ Л. А.","АМИ КЛИНИК СЕВЕР","Лиговский","Василеостровский","ЛОФТДЕНТ"]
STATUS = ["Статус · " + name for name in CLINICS]
PATH = Path("primary.enc")


def snapshot(rows, old, now):
    header = [str(x).strip() for x in rows[0]]
    if header[:6] != ["Контрагент", *CLINICS] or header[7:12] != [
            "ЭДО/Контур", "СБИС", "Ответственный", "статья", "Комментарий"]:
        raise ValueError("Unexpected columns")
    enabled = header[16:21] == STATUS
    items = []
    for row in rows[1:]:
        r = [str(x or "").strip() for x in row] + [""] * 24
        if not r[0]:
            continue
        flags = [i for i in range(5) if r[i+1].lower() == "есть"]
        if not flags:
            continue
        items.append([r[0], flags, *r[7:12], *(r[16:24] if enabled else [""]*8)])
    if not items:
        raise ValueError("Empty register")
    cutoff = (now.date()-timedelta(days=8)).isoformat()
    days = {k:v for k,v in old.get("days", {}).items() if k >= cutoff}
    days[now.date().isoformat()] = items
    return dict(days=days, clinics=CLINICS, enabled=enabled, time=now.strftime("%d.%m.%Y %H:%M"))


def main():
    from google.auth import load_credentials_from_dict
    from google.auth.transport.requests import AuthorizedSession
    from check_sources import SCOPES, SHEETS
    key = os.environ["MIA_TRACKER_PASSWORD"].encode()
    old = decrypt(load(PATH), key) if PATH.exists() else {}
    try:
        credentials, _ = load_credentials_from_dict(
            json.loads(os.environ["MIA_GOOGLE_CREDENTIALS"]), scopes=SCOPES)
        with AuthorizedSession(credentials) as session:
            response = session.get(f"{SHEETS}/{BOOK}/values/Лист1!A1:X", timeout=45)
            if not response.ok:
                print(f"::warning::Контрагенты по клиникам. Google HTTP {response.status_code}")
            response.raise_for_status()
            rows = response.json()["values"]
        data = snapshot(rows, old, datetime.now(ZoneInfo("Europe/Moscow")))
        save(PATH, encrypt(data, key), plaintext=False)
        print("Снимок контрагентов обновлён.")
    except Exception as exc:
        print(f"::warning::Снимок первички не обновлён ({type(exc).__name__}).")
    if not PATH.exists():
        save(Path(os.environ["RUNNER_TEMP"])/"pages"/"primary.enc",
             encrypt({"days": {}}, key), plaintext=False)


if __name__ == "__main__":
    main()
