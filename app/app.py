from flask import Flask

app = Flask(__name__)


@app.route("/")
def home():
    return "Applicazione Flask attiva dentro Docker"


@app.route("/salutami")
def salutami():
    return "Ciao Andrea"


@app.route("/provanuovo")
def prova():
    return "Nuovo aggiornamento"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)