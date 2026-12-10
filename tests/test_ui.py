
import os
from flask import Flask, render_template

# Mengambil lokasi folder utama project
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static")
)

@app.route("/")
@app.route("/index.html")
def index():
    return render_template("index.html")

@app.route("/caribarang.html")
def cari_barang():
    return render_template("caribarang.html")

@app.route("/dashboard.html")
def dashboard():
    return render_template("dashboard.html")

@app.route("/laporbarang.html")
def lapor_barang():
    return render_template("laporbarang.html")

if __name__ == "__main__":
    app.run(debug=True, port=5001)
