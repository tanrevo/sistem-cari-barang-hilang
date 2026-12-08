from flask import Flask, render_template

app = Flask(__name__)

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