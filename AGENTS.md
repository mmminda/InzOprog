# Instrukcje dla agentów

## Projekt i granice zmian
Śnieżka SkiPass: Python 3, Flask 3.0.3 i SQLite (`sqlite3`). Zachowuj prosty podział MVC.
Przed wprowadzeniem zmian przeczytaj: `README.md`, `docs/architektura-mvc.md`, `docs/przeplywy.md` oraz `docs/decyzje/001-regula-kolizji-karnetu.md`.
Reguły biznesowe (walidacja dat, kolizje terminów, statusy) zmieniaj wyłącznie w warstwie modelu (`models/karnet.py`). Kontroler (`app.py`) obsługuje wyłącznie żądania HTTP, wywołuje funkcje modelu i wybiera widok lub przekierowanie. Widok (`templates/layout.html`) odpowiada wyłącznie za prezentację danych i formularze.
Zmiany tras URL, schematu bazy SQLite oraz zewnętrznych zależności uzgodnij z zespołem przed edycją.
Używaj lokalnych danych testowych i konta demonstracyjnego nr 1 (`Jan Nowak`). Nie ujawniaj kluczy ani haseł.
Operacje `git commit`, `git push` i wdrożenie wykonuj wyłącznie na wyraźne polecenie użytkownika.

## Komendy z katalogu głównego
* Inicjalizacja bazy: `python -m flask --app app init-db` (Windows: `.\.venv\Scripts\python.exe -m flask --app app init-db`)
* Start lokalny: `python -m flask --app app run` (Windows: `.\.venv\Scripts\python.exe -m flask --app app run`)
* Testy automatyczne: `python -m pytest -q` (Windows: `.\.venv\Scripts\python.exe -m pytest -q`)
* Przegląd zmian: `git status --short` oraz `git diff HEAD`

## Sposób pracy
Najpierw przedstaw plan zmian i listę plików do edycji. Poczekaj na akceptację zespołu przed modyfikacją kodu.
Jeśli istniejący kod różni się od opisu w dokumentacji, wskaż rozbieżność przed wprowadzeniem zmian.
Po wykonaniu zadania wypisz zmodyfikowane pliki, uruchomione komendy oraz rzeczywiste wyniki testów.
Oznacz próby lub testy, których nie udało się uruchomić, i podaj powód.