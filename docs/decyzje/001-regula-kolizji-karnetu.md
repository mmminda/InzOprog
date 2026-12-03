# 001. Umiejscowienie reguły kolizji karnetów oraz zakaz duplikacji tego samego typu karnetu w jednym dniu

* **Status:** Zaakceptowana
* **Data:** 2026-12-03
* **Dotyczy:** Funkcja F02 (`models/karnet.py`, `app.py`)

## Kontekst
W aplikacji Śnieżka SkiPass użytkownik kupuje całodzienne karnety narciarskie na konkretną datę (`data_waznosci`). Należało rozstrzygnąć, w której warstwie architektury MVC powinna znajdować się walidacja zapobiegająca przypadkowemu podwójnemu zakupowi tego samego rodzaju karnetu przez jednego użytkownika na ten sam dzień, przy jednoczesnym umożliwieniu zakupu innych typów karnetów (np. Karnet Dorosły + Karnet Dziecko dla rodziny).

## Rozważane opcje
1. **Walidacja wyłącznie po stronie widoku HTML (atrybuty formularza):** Prosta w implementacji, ale niemożliwa do zastosowania przy sprawdzaniu stanu istniejących rekordów w bazie SQLite i łatwa do ominięcia.
2. **Sprawdzanie kolizji bezpośrednio w funkcji widoku/kontrolera (`app.py`):** Rozwiązanie zastosowane pierwotnie w v0.1, które miesza obsługę żądań HTTP z zapytaniami SQL i utrudnia testowanie logiki bez uruchamiania kontekstu serwera Flask.
3. **Wydzielenie reguły kolizji i zapisu do funkcji modelu (`models/karnet.py`):** Kontroler przekazuje surowe dane wejściowe do modelu, a model w jednej operacji sprawdza spójność danych, brak aktywnego karnetu o tym samym `(uzytkownik_id, oferta_id, data_waznosci)` oraz wykonuje zapis.

## Decyzja
Wybieramy **Opcję 3** – reguła kolizji oraz walidacja daty należą wyłącznie do warstwy modelu (`zarezerwuj_karnet` w `models/karnet.py`). Kolizja dotyczy wyłącznie kombinacji tego samego użytkownika, tego samego rodzaju karnetu (`oferta_id`), tej samej daty oraz statusu `'Aktywny'` (anulowany karnet zwalnia termin).

## Skutek
* **Testowalność:** Regułę kolizji i warunki brzegowe można weryfikować szybkimi testami jednostkowymi (`pytest`) bez uruchamiania serwera HTTP.
* **Czysty kontroler:** Plik `app.py` jest krótki i odpowiada wyłącznie za routing, obsługę komunikatów `flash` oraz przekierowania.
* **Spójność danych:** Niezależnie od tego, skąd w przyszłości zostanie wywołany zakup (np. z nowego widoku lub API w v2), reguła blokująca duplikaty zadziała identycznie.