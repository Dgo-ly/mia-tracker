"""Generate an encrypted journal for Pages without storing raw rows."""
import json
import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from google.auth import load_credentials_from_dict
from google.auth.transport.requests import AuthorizedSession
from check_sources import SCOPES, SHEETS
from tracker import encrypt, save

BOOK = "1SUnjYC-Zq4cFwJQUlpJh3hD9eErxkoS7_da4VKlqMv8"


def main():
    credentials, _ = load_credentials_from_dict(
        json.loads(os.environ["MIA_GOOGLE_CREDENTIALS"]), scopes=SCOPES)
    with AuthorizedSession(credentials) as session:
        response = session.get(f"{SHEETS}/{BOOK}/values/Документы!A1:M1001", timeout=30)
        response.raise_for_status()
        rows = response.json()["values"]
    if rows[0] != ["Клиника","Контрагент","Документ и период","Проверено","Кому запрос","Имя / отдел","Запрос","Напоминание 1","Напоминание 2","Срок ответа","Получено","Закрыто","Комментарий"]:
        raise ValueError("Unexpected columns")
    data = {"rows": rows, "time": datetime.now(ZoneInfo("Europe/Moscow")).strftime("%d.%m.%Y %H:%M")}
    save(Path(os.environ["RUNNER_TEMP"]) / "pages" / "journal.enc",
         encrypt(data, os.environ["MIA_TRACKER_PASSWORD"].encode()), plaintext=False)


if __name__ == "__main__":
    try:
        main()
        print("Журнал первички загружен.")
    except Exception:
        raise SystemExit("Журнал первички недоступен. Проверьте доступ Google и заголовки.") from None
