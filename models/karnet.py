from __future__ import annotations
import uuid
from datetime import date
from db import get_db, DB_NAME


def pobierz_oferty(db_path: str = DB_NAME):
    conn = get_db(db_path)
    oferty = conn.execute("SELECT id, nazwa, cena, opis FROM oferta ORDER BY id").fetchall()
    conn.close()
    return oferty


def pobierz_uzytkownika(uzytkownik_id: int, db_path: str = DB_NAME):
    conn = get_db(db_path)
    user = conn.execute(
        "SELECT id, imie, email FROM uzytkownik WHERE id = ?", (uzytkownik_id,)
    ).fetchone()
    conn.close()
    return user


def pobierz_karnety_uzytkownika(uzytkownik_id: int, db_path: str = DB_NAME):
    conn = get_db(db_path)
    karnety = conn.execute(
        """
        SELECT k.id, k.data_waznosci, k.kod_qr, k.status, o.nazwa AS oferta_nazwa, o.cena
        FROM karnet k
        JOIN oferta o ON k.oferta_id = o.id
        WHERE k.uzytkownik_id = ?
        ORDER BY k.id DESC
        """,
        (uzytkownik_id,),
    ).fetchall()
    conn.close()
    return karnety


def zarezerwuj_karnet(
    uzytkownik_id: int,
    oferta_id: int | None,
    data_waznosci: str,
    dzisiaj: date | None = None,
    db_path: str = DB_NAME,
) -> tuple[bool, str]:
    """
    Realizuje reguły biznesowe funkcji F02:
    1. Wymagalność pól oferta_id i data_waznosci.
    2. Poprawny format daty ISO (RRRR-MM-DD) oraz data >= dzisiaj.
    3. Brak kolizji z innym aktywnym karnetem tego samego typu w tym samym dniu.
    Zwraca krotkę (sukces: bool, komunikat: str).
    """
    if dzisiaj is None:
        dzisiaj = date.today()

    if not oferta_id or not data_waznosci:
        return False, "Błąd: Wszystkie pola są wymagane. Wybierz rodzaj karnetu i datę ważności."

    try:
        wybrana_data = date.fromisoformat(data_waznosci)
    except ValueError:
        return False, "Błąd: Niepoprawny format daty (oczekiwano RRRR-MM-DD)."

    if wybrana_data < dzisiaj:
        return False, "Błąd: Data ważności karnetu nie może być z przeszłości."

    conn = get_db(db_path)
    try:
        oferta_istnieje = conn.execute(
            "SELECT id FROM oferta WHERE id = ?", (oferta_id,)
        ).fetchone()
        if not oferta_istnieje:
            return False, "Błąd: Wybrany rodzaj karnetu nie istnieje w ofercie."

        kolizja = conn.execute(
            """
            SELECT id FROM karnet
            WHERE uzytkownik_id = ? AND oferta_id = ? AND data_waznosci = ? AND status = 'Aktywny'
            """,
            (uzytkownik_id, oferta_id, data_waznosci),
        ).fetchone()

        if kolizja:
            return (
                False,
                "Błąd: Posiadasz już aktywny karnet tego samego typu na wybrany dzień. Wybierz inną datę lub anuluj obecny karnet.",
            )

        kod_qr = f"QR-{uuid.uuid4().hex[:6].upper()}"
        with conn:
            conn.execute(
                """
                INSERT INTO karnet (uzytkownik_id, oferta_id, data_waznosci, kod_qr, status)
                VALUES (?, ?, ?, ?, 'Aktywny')
                """,
                (uzytkownik_id, oferta_id, data_waznosci, kod_qr),
            )
        return True, f"Karnet został pomyślnie zarezerwowany! Wygenerowano kod: {kod_qr}"
    finally:
        conn.close()


def anuluj_karnet_uzytkownika(
    karnet_id: int, uzytkownik_id: int, db_path: str = DB_NAME
) -> tuple[bool, str]:
    """Realizuje reguły biznesowe funkcji F03 (anulowanie aktywnego karnetu)."""
    conn = get_db(db_path)
    try:
        karnet = conn.execute(
            "SELECT id, status FROM karnet WHERE id = ? AND uzytkownik_id = ?",
            (karnet_id, uzytkownik_id),
        ).fetchone()

        if not karnet:
            return False, "Błąd: Nie znaleziono wskazanego karnetu przypisanego do Twojego konta."
        if karnet["status"] != "Aktywny":
            return False, "Błąd: Ten karnet został już wcześniej anulowany."

        with conn:
            conn.execute(
                "UPDATE karnet SET status = 'Anulowany' WHERE id = ? AND uzytkownik_id = ?",
                (karnet_id, uzytkownik_id),
            )
        return True, "Karnet został pomyślnie anulowany. Termin został zwolniony."
    finally:
        conn.close()