# Architektura MVC – Śnieżka SkiPass

## Moduły (stan aktualny – v1.0)
* **Kontroler:** [app.py](../app.py) – definiuje trasy aplikacji Flask (`GET /`, `GET/POST /kup`, `GET /moje-karnety`, `POST /anuluj/<karnet_id>`), odczytuje parametry formularzy, wywołuje funkcje warstwy modelu oraz przekazuje dane lub komunikaty `flash` do szablonu.
* **Model:** [models/karnet.py](../models/karnet.py) – zawiera operacje CRUD na tabelach `oferta`, `uzytkownik` i `karnet` oraz reguły biznesowe (walidacja daty ważności, sprawdzanie kolizji aktywnego karnetu tego samego typu w jednym dniu, generowanie kodu QR, zmiana statusu na `Anulowany`).
* **Warstwa bazy danych:** [db.py](../db.py) – zarządza połączeniem z lokalną bazą SQLite (`sniezka.db`), włącza obsługę kluczy obcych (`PRAGMA foreign_keys = ON`) oraz inicjalizuje schemat i dane startowe.
* **Widok:** [templates/layout.html](../templates/layout.html) – wspólny szablon HTML/CSS renderujący widoki `W01` (Oferta), `W02` (Formularz zakupu) oraz `W03` (Moje karnety) wraz z nawigacją i komunikatami walidacji.
* **Testy:** [tests/test_karnet.py](../tests/test_karnet.py) – testy jednostkowe `pytest` weryfikujące reguły modelu dla funkcji F02 na izolowanej bazie tymczasowej.

## Elementy planowane (v2 – poza zakresem obecnej implementacji)
* `models/usluga.py` oraz rozbudowa widoków o obsługę funkcji **F04** (rezerwacja sprzętu i lekcji z instruktorem).
* Panel administracyjny i trasy edycji cennika dla funkcji **F05**.

## Zależności między modułami
Kontroler (`app.py`) wywołuje funkcje z modelu (`models/karnet.py`) i renderuje widok (`templates/layout.html`). Model korzysta z modułu połączenia z bazą (`db.py`), który zapisuje dane w pliku `sniezka.db`. Widok nie komunikuje się bezpośrednio z bazą danych.

```mermaid
flowchart LR
    U[Użytkownik / Przeglądarka] --> K[Kontroler: app.py]
    K --> M[Model: models/karnet.py]
    M --> D[Warstwa DB: db.py]
    D --> B[(Baza SQLite: sniezka.db)]
    K --> W[Widok: templates/layout.html]