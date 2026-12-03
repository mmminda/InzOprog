# Przepływy funkcji i weryfikacja

## F02 – Rezerwacja i zakup wybranego karnetu na wskazany dzień

### Opis przepływu
* **Punkt startu użytkownika:** Widok `W01` (kliknięcie przycisku zakupu przy wybranym karnecie) lub bezpośrednie przejście do widoku `W02` (`/kup`).
* **Dane wejściowe:** `oferta_id` (identyfikator wybranego karnetu z tabeli `oferta`), `data_waznosci` (data w formacie `RRRR-MM-DD`) oraz niejawny kontekst `DEMO_USER_ID = 1`.
* **Trasa HTTP:** `POST /kup` w kontrolerze [app.py](../app.py).
* **Przebieg krok po kroku:**
  1. Kontroler `w02_kup()` odbiera dane z formularza HTML i przekazuje je do funkcji modelu `zarezerwuj_karnet()` w [models/karnet.py](../models/karnet.py).
  2. Model weryfikuje obecność wymaganych pól oraz poprawność formatu daty (`date.fromisoformat`).
  3. Model sprawdza, czy `data_waznosci >= date.today()`.
  4. Model odpytuje bazę SQLite przez `db.py`, czy użytkownik nie posiada już rekordu w tabeli `karnet` ze statusem `'Aktywny'` dla tego samego `oferta_id` i tej samej `data_waznosci`.
  5. **Ścieżka sukcesu:** Model generuje unikalny `kod_qr` (`QR-XXXXXX`), zapisuje nowy rekord ze statusem `'Aktywny'` w tabeli `karnet` i zwraca `(True, komunikat)`. Kontroler ustawia komunikat `flash(..., "success")` i przekierowuje (`302`) na widok `W03` (`/moje-karnety`).
  6. **Ścieżka błędu / kolizji:** Model przerywa operację bez zapisu do bazy i zwraca `(False, komunikat)`. Kontroler ustawia `flash(..., "error")` i ponownie renderuje formularz `W02` z zachowaniem wybranego karnetu.

---

### Zapis polecenia i decyzji zespołu
* **Użyte polecenie dla agenta (etap planu i refaktoryzacji):**
  > „Przeczytaj AGENTS.md, mapę MVC oraz aktualny plik app.py. Wskaż, gdzie obecnie działa reguła kolizji karnetów w funkcji F02. Zaproponuj wydzielenie warstwy modelu do models/karnet.py oraz połączenia bazy do db.py, zachowując obecne trasy URL i schemat SQLite. Dodaj testy jednostkowe w tests/test_karnet.py.”
* **Decyzja zespołu:**
  Przyjęliśmy w całości propozycję wydzielenia `db.py` oraz `models/karnet.py` i przeniesienia tam funkcji `zarezerwuj_karnet()` z opcjonalnym parametrem `dzisiaj` oraz `db_path`. Dzięki temu reguła kolizji oraz walidacja daty są w pełni niezależne od żądań HTTP Flaska i można je testować automatycznie na tymczasowej bazie SQLite bez modyfikowania produkcyjnego pliku `sniezka.db`.

---

### Wyniki sprawdzenia funkcji F02

Założenie wstępne dla prób: czysta baza danych z użytkownikiem `Jan Nowak (id=1)` oraz ofertą karnetów (`id=1: Karnet Dorosły`, `id=3: Karnet Dziecko`). Data bieżąca testu: `2026-12-03`.

| Próba | Dane wejściowe | Wynik oczekiwany | Wynik faktyczny | Status |
| :--- | :--- | :--- | :--- | :--- |
| **1. Próba poprawna** (wolny termin) | `oferta_id = 1` (Karnet Dorosły), `data_waznosci = "2026-12-20"` | Zapis rekordu w tabeli `karnet` ze statusem `Aktywny`, wygenerowanie kodu `QR-...`, przekierowanie do `W03` i widoczność karnetu także po restarcie serwera. | Zwrócono `True`, wygenerowano kod `QR-...`, karnet pojawił się na górze listy w widoku `W03` i przetrwał ponowne uruchomienie aplikacji. | **Działa** (potwierdzone testem `test_f02_poprawna_rezerwacja`) |
| **2. Próba błędna** (kolizja aktywnego karnetu) | Ponowny zakup: `oferta_id = 1` (Karnet Dorosły), `data_waznosci = "2026-12-20"` przy istniejącym aktywnym karnecie z Próby 1 | Odrzucenie zapisu, brak duplikatu w bazie, wyświetlenie komunikatu błędu o posiadaniu aktywnego karnetu tego typu na wybrany dzień. | Zwrócono `False` oraz komunikat: *„Błąd: Posiadasz już aktywny karnet tego samego typu na wybrany dzień...”*. Liczba rekordów w bazie nie wzrosła. | **Działa** (potwierdzone testem `test_f02_odrzucenie_kolizji_tego_samego_karnetu_w_tym_samym_dniu`) |
| **3. Próba brzegowa** (inny typ karnetu w ten sam dzień) | `oferta_id = 3` (Karnet Dziecko), `data_waznosci = "2026-12-20"` | Brak kolizji (inny `oferta_id`), zapis drugiego karnetu dla dziecka na ten sam dzień. | Zwrócono `True` i zapisano drugi karnet na dzień `2026-12-20`. | **Działa** (potwierdzone testem `test_f02_akceptacja_innego_typu_karnetu_w_tym_samym_dniu`) |
| **4. Próba błędna** (data z przeszłości) | `oferta_id = 1`, `data_waznosci = "2026-12-01"` | Odrzucenie formularza z komunikatem o niedozwolonej dacie z przeszłości. | Zwrócono `False` oraz komunikat: *„Błąd: Data ważności karnetu nie może być z przeszłości.”* | **Działa** (potwierdzone testem `test_f02_odrzucenie_daty_z_przeszlosci`) |