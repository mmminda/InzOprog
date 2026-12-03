from datetime import date
import pytest
from db import init_db, DEMO_USER_ID
from models.karnet import zarezerwuj_karnet, anuluj_karnet_uzytkownika, pobierz_karnety_uzytkownika


@pytest.fixture
def test_db(tmp_path):
    db_file = str(tmp_path / "test_sniezka.db")
    init_db(db_file)
    return db_file


def test_f02_poprawna_rezerwacja(test_db):
    sukces, msg = zarezerwuj_karnet(
        uzytkownik_id=DEMO_USER_ID,
        oferta_id=1,
        data_waznosci="2026-12-20",
        dzisiaj=date(2026, 12, 3),
        db_path=test_db,
    )
    assert sukces is True
    assert "QR-" in msg
    karnety = pobierz_karnety_uzytkownika(DEMO_USER_ID, db_path=test_db)
    assert len(karnety) == 1
    assert karnety[0]["status"] == "Aktywny"


def test_f02_odrzucenie_kolizji_tego_samego_karnetu_w_tym_samym_dniu(test_db):
    # Pierwszy zakup – poprawny
    zarezerwuj_karnet(DEMO_USER_ID, 1, "2026-12-20", dzisiaj=date(2026, 12, 3), db_path=test_db)

    # Próba zakupu tego samego typu karnetu (id=1) na tę samą datę
    sukces, msg = zarezerwuj_karnet(
        uzytkownik_id=DEMO_USER_ID,
        oferta_id=1,
        data_waznosci="2026-12-20",
        dzisiaj=date(2026, 12, 3),
        db_path=test_db,
    )
    assert sukces is False
    assert "Posiadasz już aktywny karnet" in msg


def test_f02_akceptacja_innego_typu_karnetu_w_tym_samym_dniu(test_db):
    zarezerwuj_karnet(DEMO_USER_ID, 1, "2026-12-20", dzisiaj=date(2026, 12, 3), db_path=test_db)
    # Karnet Dziecko (id=3) w ten sam dzień – brak kolizji
    sukces, _ = zarezerwuj_karnet(
        uzytkownik_id=DEMO_USER_ID,
        oferta_id=3,
        data_waznosci="2026-12-20",
        dzisiaj=date(2026, 12, 3),
        db_path=test_db,
    )
    assert sukces is True


def test_f02_odrzucenie_daty_z_przeszlosci(test_db):
    sukces, msg = zarezerwuj_karnet(
        uzytkownik_id=DEMO_USER_ID,
        oferta_id=1,
        data_waznosci="2026-12-01",
        dzisiaj=date(2026, 12, 3),
        db_path=test_db,
    )
    assert sukces is False
    assert "przeszłości" in msg