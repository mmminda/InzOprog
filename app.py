from flask import Flask, render_template, request, redirect, url_for, flash
from db import init_db, DEMO_USER_ID
from models.karnet import (
    pobierz_oferty,
    pobierz_uzytkownika,
    pobierz_karnety_uzytkownika,
    zarezerwuj_karnet,
    anuluj_karnet_uzytkownika,
)

app = Flask(__name__)
app.secret_key = "sniezka-sekretny-klucz-v1"


@app.cli.command("init-db")
def init_db_command():
    """Inicjalizuje bazę danych SQLite i dodaje dane startowe."""
    init_db()
    print("Baza danych sniezka.db została zainicjalizowana pomyślnie.")


init_db()


@app.route("/")
def w01_oferta():
    oferty = pobierz_oferty()
    user = pobierz_uzytkownika(DEMO_USER_ID)
    return render_template("layout.html", view="W01", oferty=oferty, user=user)


@app.route("/kup", methods=["GET", "POST"])
def w02_kup():
    oferty = pobierz_oferty()
    user = pobierz_uzytkownika(DEMO_USER_ID)
    wybrana_oferta_id = request.args.get("oferta_id", type=int)

    if request.method == "POST":
        oferta_id = request.form.get("oferta_id", type=int)
        data_waznosci = request.form.get("data_waznosci", "").strip()

        sukces, komunikat = zarezerwuj_karnet(
            uzytkownik_id=DEMO_USER_ID,
            oferta_id=oferta_id,
            data_waznosci=data_waznosci,
        )

        if not sukces:
            flash(komunikat, "error")
            return render_template(
                "layout.html", view="W02", oferty=oferty, user=user, wybrana_oferta_id=oferta_id
            )

        flash(komunikat, "success")
        return redirect(url_for("w03_moje_karnety"))

    return render_template(
        "layout.html", view="W02", oferty=oferty, user=user, wybrana_oferta_id=wybrana_oferta_id
    )


@app.route("/moje-karnety")
def w03_moje_karnety():
    user = pobierz_uzytkownika(DEMO_USER_ID)
    karnety = pobierz_karnety_uzytkownika(DEMO_USER_ID)
    return render_template("layout.html", view="W03", karnety=karnety, user=user)


@app.route("/anuluj/<int:karnet_id>", methods=["POST"])
def anuluj_karnet(karnet_id):
    sukces, komunikat = anuluj_karnet_uzytkownika(karnet_id, DEMO_USER_ID)
    flash(komunikat, "success" if sukces else "error")
    return redirect(url_for("w03_moje_karnety"))


if __name__ == "__main__":
    app.run(debug=True)