"""
Tugas 12 - Aplikasi Flask sederhana untuk dideploy ke platform PaaS.
"""

import os
import datetime
from flask import Flask, jsonify

app = Flask(__name__)

NAMA_KELOMPOK = "Kelompok 5"


@app.route("/")
def index():
    # TODO 1: kembalikan response yang menampilkan NAMA_KELOMPOK dan
    # waktu server saat ini (datetime.datetime.now()).
    waktu_server = datetime.datetime.now()

    return f"""
    <html>
        <head>
            <title>FoodGo - Implementasi PaaS</title>
        </head>
        <body>
            <h1>FoodGo - Implementasi PaaS</h1>
            <p>Nama Kelompok: {NAMA_KELOMPOK}</p>
            <p>Waktu Server: {waktu_server}</p>
            <p>Status: Aplikasi berjalan dengan baik.</p>
        </body>
    </html>
    """

@app.route("/health")
def health():
    # TODO 2: kembalikan JSON status sehat, mis. {"status": "ok", "timestamp": ...}
    return jsonify({
        "status": "ok",
        "timestamp": datetime.datetime.now().isoformat()
})


if __name__ == "__main__":
    # Platform PaaS umumnya menyediakan PORT lewat environment variable.
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
