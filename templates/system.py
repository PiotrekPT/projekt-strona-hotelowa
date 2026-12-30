from flask import Flask, render_template, request
import pyodbc
app = Flask(__name__)

CONN_STR = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    "SERVER=localhost\\SQLEXPRESS02;"   
    "DATABASE=HotelSiteDataBase;"                 
    "Trusted_Connection=yes;"         # logowanie kontem Windows
    "TrustServerCertificate=yes;"
)   


def polacz():
    return pyodbc.connect(CONN_STR)


@app.route("/pokoje")
def pokoje():
    with polacz() as conn:
        wiersze = conn.cursor().execute("SELECT * FROM Pokoje").fetchall()
    return render_template("pokoje.html", pokoje=wiersze)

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