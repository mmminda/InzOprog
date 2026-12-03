import sqlite3

DB_NAME = "sniezka.db"
DEMO_USER_ID = 1


def get_db(db_path: str = DB_NAME):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path: str = DB_NAME):
    conn = get_db(db_path)
    with conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS uzytkownik (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                imie TEXT NOT NULL,
                email TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS oferta (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nazwa TEXT NOT NULL,
                cena REAL NOT NULL,
                opis TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS karnet (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                uzytkownik_id INTEGER NOT NULL,
                oferta_id INTEGER NOT NULL,
                data_waznosci TEXT NOT NULL,
                kod_qr TEXT NOT NULL,
                status TEXT NOT NULL,
                FOREIGN KEY (uzytkownik_id) REFERENCES uzytkownik(id),
                FOREIGN KEY (oferta_id) REFERENCES oferta(id)
            )
        """)

        user_exists = conn.execute(
            "SELECT id FROM uzytkownik WHERE id = ?", (DEMO_USER_ID,)
        ).fetchone()
        if not user_exists:
            conn.execute(
                "INSERT INTO uzytkownik (id, imie, email) VALUES (?, ?, ?)",
                (DEMO_USER_ID, "Jan Nowak", "jan.nowak@example.com"),
            )

        offers_count = conn.execute("SELECT COUNT(*) AS cnt FROM oferta").fetchone()["cnt"]
        if offers_count == 0:
            oferty_startowe = [
                ("Karnet Dorosły (Normalny)", 79.00, "Całodzienny dostęp do wszystkich wyciągów stacji Śnieżka."),
                ("Karnet Student (Ulgowy)", 59.00, "Zniżka dla uczniów i studentów za okazaniem ważnej legitymacji."),
                ("Karnet Dziecko", 39.00, "Całodzienny karnet dla dzieci do 12 roku życia."),
            ]
            conn.executemany(
                "INSERT INTO oferta (nazwa, cena, opis) VALUES (?, ?, ?)",
                oferty_startowe,
            )
    conn.close()