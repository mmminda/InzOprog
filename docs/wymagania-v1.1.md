# Wymagania wersji 1.1

Kolejność: **F06 przed F07**, ponieważ **F06** wykorzystuje wyłącznie istniejącą tabelę `karnet` i nie wymaga zmian schematu bazy danych w `db.py`, natomiast **F07** wymaga dodania nowej kolumny `notatka` w tabeli `karnet` oraz zachowania zgodności z dotychczasowymi rekordami.

---

## F06 Filtrowanie listy „Moje karnety” po statusie
* **Potrzeba i źródło:** Podczas przeklikania pełnej ścieżki użytkownika w wersji MVP 1.0 (`W01` $\rightarrow$ `W02` $\rightarrow$ `W03` $\rightarrow$ anulowanie karnetu) zaobserwowaliśmy (własna obserwacja zespołu), że w widoku `W03` (`/moje-karnety`) wszystkie karnety — zarówno `Aktywny`, jak i `Anulowany` — wyświetlają się na jednej wspólnej liście. Przy większej liczbie transakcji w sezonie utrudnia to szybkie odnalezienie aktywnego kodu QR gotowego do okazania przy bramce wyciągu.
* **Użytkownik:** Jako klient stacji narciarskiej „Śnieżka” chcę filtrować listę swoich karnetów według statusu (`Wszystkie`, `Aktywny`, `Anulowany`), aby natychmiast wyświetlić wyłącznie ważne karnety lub sprawdzić historię anulowanych rezerwacji.
* **W zakresie:** Dodanie formularza filtra statusu na widoku `W03` (`GET /moje-karnety?status=...`) z opcjami `Wszystkie` (domyślnie), `Aktywny` oraz `Anulowany`, obsługa parametru zapytania w kontrolerze `app.py` (`w03_moje_karnety`) oraz filtrowanie rekordów w funkcji modelu `pobierz_karnety_uzytkownika()` w `models/karnet.py`.
* **Poza zakresem:** Filtrowanie po przedziale dat (`od–do`), sortowanie po cenie oraz wyszukiwanie pełnotekstowe po kodzie QR.
* **Powiązanie z architekturą:** Widok `W03` (`templates/layout.html`), kontroler `app.py` (trasa `GET /moje-karnety`), model `models/karnet.py` (funkcja `pobierz_karnety_uzytkownika`), tabela `karnet` (kolumna `status`, bez zmian schematu w `db.py`).
* **Zależność od drugiej funkcji:** Brak — funkcję można wdrożyć i przetestować całkowicie niezależnie od `F07`.

| Kryterium | Stan początkowy | Działanie | Oczekiwany wynik |
| :--- | :--- | :--- | :--- |
| **F06-K1 typowy** | Użytkownik `Jan Nowak (id=1)` posiada w bazie 2 karnety ze statusem `Aktywny` oraz 1 karnet ze statusem `Anulowany`. | Na widoku `W03` (`/moje-karnety`) użytkownik wybiera w filtrze opcję `Aktywny` i zatwierdza wybór (`GET /moje-karnety?status=Aktywny`). | Lista na widoku `W03` wyświetla dokładnie 2 karnety ze statusem `Aktywny`, ukrywa rekord ze statusem `Anulowany`, a wybrana opcja `Aktywny` pozostaje zaznaczona w filtrze. |
| **F06-K2 błędny** | Użytkownik `Jan Nowak (id=1)` posiada w bazie 2 karnety (`1 Aktywny`, `1 Anulowany`). | Użytkownik otwiera adres z nieobsługiwaną wartością parametru `GET /moje-karnety?status=Wygasly`. | System odrzuca niepoprawną wartość filtra, wyświetla komunikat błędu `„Błąd: Nieprawidłowy status filtra. Dozwolone wartości: Wszystkie, Aktywny, Anulowany.”` oraz prezentuje pełną listę wszystkich 2 karnetów użytkownika. |
| **F06-K3 brzegowy** | Użytkownik `Jan Nowak (id=1)` posiada w bazie wyłącznie 2 karnety ze statusem `Aktywny` (0 karnetów ze statusem `Anulowany`). | Na widoku `W03` użytkownik wybiera w filtrze opcję `Anulowany` i zatwierdza wybór (`GET /moje-karnety?status=Anulowany`). | Lista karnetów nie zawiera żadnego wiersza, a na stronie pojawia się czytelny komunikat `„Brak karnetów spełniających wybrane kryterium statusu.”`. |

---

## F07 Dodanie i edycja notatki identyfikacyjnej przy karnecie
* **Potrzeba i źródło:** W wersji MVP 1.0 użytkownik może kupić kilka różnych karnetów na ten sam dzień (np. `Karnet Dorosły` oraz `Karnet Dziecko` dla rodziny — co potwierdziliśmy w testach `F02`), ale na widoku `W03` rozróżnia je wyłącznie po losowym kodzie `QR-XXXXXX` (własna obserwacja zespołu). Przypuszczamy, że przy zakupie karnetów dla kilku osób brak podpisu (np. imienia narciarza) utrudnia szybkie wskazanie właściwego kodu QR przy bramce wyciągu.
* **Użytkownik:** Jako klient kupujący karnety dla siebie lub rodziny chcę zapisać krótką notatkę tekstową przy wybranym karnecie na liście „Moje karnety”, aby łatwo rozpoznać, dla kogo przeznaczony jest dany kod QR.
* **W zakresie:** Dodanie kolumny `notatka TEXT` (domyślnie `NULL`) w tabeli `karnet` w `db.py` (z zachowaniem dotychczasowych rekordów bez notatki), formularz zapisu/edycji notatki o długości od 1 do 60 znaków przy karnecie na widoku `W03` (`templates/layout.html`), trasa `POST /karnet/<int:karnet_id>/notatka` w `app.py` oraz walidacja i zapis w modelu `models/karnet.py` (`zapisz_notatke_karnetu()`).
* **Poza zakresem:** Dodawanie załączników lub zdjęć, współdzielenie notatek między różnymi kontami użytkowników oraz blokowanie edycji notatki po upływie daty ważności karnetu.
* **Powiązanie z architekturą:** Baza danych `db.py` (nowa kolumna `notatka` w tabeli `karnet`), model `models/karnet.py` (nowa funkcja `zapisz_notatke_karnetu` oraz odczyt kolumny `notatka` w `pobierz_karnety_uzytkownika`), kontroler `app.py` (nowa trasa `POST /karnet/<int:karnet_id>/notatka`), widok `W03` (`templates/layout.html`).
* **Zależność od drugiej funkcji:** Brak zależności funkcjonalnej (notatkę można zapisać na pełnej liście w `W03` niezależnie od filtra `F06`), jednak realizujemy ją jako drugą w kolejności ze względu na konieczność rozszerzenia schematu bazy danych w `db.py`.

| Kryterium | Stan początkowy | Działanie | Oczekiwany wynik |
| :--- | :--- | :--- | :--- |
| **F07-K1 typowy** | Karnet o `id=1` należący do użytkownika `Jan Nowak (id=1)` ma puste pole `notatka` (`NULL`). | Użytkownik wpisuje w polu notatki przy karnecie `id=1` tekst `„Dla Janka – narty”` (17 znaków) i klika `„Zapisz notatkę”` (`POST /karnet/1/notatka`). | Rekord w tabeli `karnet` zostaje zaktualizowany, pojawia się komunikat sukcesu `„Notatka do karnetu została zapisana.”`, a po odświeżeniu strony `W03` przy karnecie `id=1` widoczna jest treść `„Dla Janka – narty”`. |
| **F07-K2 błędny** | Karnet o `id=1` należący do użytkownika `Jan Nowak (id=1)` posiada zapisaną notatkę `„Karnet syna”`. | Użytkownik wpisuje przy karnecie `id=1` ciąg składający się z `61` znaków (`"A" * 61`) i klika `„Zapisz notatkę”`. | Model odrzuca zapis, system wyświetla komunikat błędu `„Błąd: Notatka może zawierać maksymalnie 60 znaków.”`, a po odświeżeniu widoku `W03` przy karnecie `id=1` nadal widnieje poprzednia treść `„Karnet syna”`. |
| **F07-K3 brzegowy** | Karnet o `id=2` należący do użytkownika `Jan Nowak (id=1)` ma puste pole `notatka` (`NULL`). | Użytkownik wpisuje przy karnecie `id=2` ciąg o dokładnej maksymalnej długości `60` znaków (`"B" * 60`) i klika `„Zapisz notatkę”`. | System akceptuje graniczną długość, zapisuje rekord w bazie SQLite, wyświetla komunikat sukcesu `„Notatka do karnetu została zapisana.”`, a po odświeżeniu strony `W03` widoczne są wszystkie `60` znaków przy karnecie `id=2`. |

## Przegląd wzajemny wymagań (Lab 06)
* Karty funkcji 'F06' i 'F07' oraz wszystkie 6 kryteriów akceptacji zostały zweryfikowane przez obu członków zespołu pod kątem jednoznaczności stanu początkowego, działania i oczekiwanego wyniku.
