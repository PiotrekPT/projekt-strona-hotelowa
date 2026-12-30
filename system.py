from flask import Flask, render_template, request
import pyodbc
app = Flask(__name__)

CONN_STR = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=localhost\\SQLEXPRESS;"   
    "DATABASE=HotelSiteDataBase;"                 
    "Trusted_Connection=yes;"         # logowanie kontem Windows
    "TrustServerCertificate=yes;"
)   


def polacz():
    return pyodbc.connect(CONN_STR)


def pobierz_pokoje(osoby=1):
    # widok v_pokoje_oferta zwraca tylko czynne pokoje, razem z udogodnieniami
    with polacz() as conn:
        return conn.cursor().execute(
            "SELECT * FROM v_pokoje_oferta WHERE pojemnosc >= ? ORDER BY cena_za_dobe",
            osoby,
        ).fetchall()


@app.route("/")
def index():
    return render_template("index.html", pokoje=pobierz_pokoje())


@app.route("/pokoje")
def pokoje():
    osoby = request.args.get("osoby", 1, type=int)   # np. /pokoje?osoby=4
    return render_template("pokoje.html", pokoje=pobierz_pokoje(osoby), osoby=osoby)

@app.route("/rezerwuj", methods=["POST"])
def rezerwuj():
    with polacz() as conn:
        conn.cursor().execute(
            """INSERT INTO Rezerwacje
                   (uzytkownik_id, pokoj_id, data_start, data_koniec,
                    sposob_platnosci, czy_oplacone, do_zaplaty, status)
               VALUES (?, ?, ?, ?, ?, 0, ?, 'oczekujaca')""",
            request.form["uzytkownik"], request.form["pokoj"],
            request.form["od"], request.form["do"],
            request.form["platnosc"], request.form["kwota"],
        )
        conn.commit()
    return "Zarezerwowano!"

if __name__ == "__main__":
    app.run(debug=True)