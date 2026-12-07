from flask import Flask, jsonify, request, session
from flask_cors import CORS
import sqlite3
from koneksi import BASE_DIR
import os
from werkzeug.security import generate_password_hash, check_password_hash

DATABASE_PATH = os.path.join(BASE_DIR, "SistemRental.db")

from koneksi import get_connection

app = Flask(__name__)

app.secret_key = "rentride_secret_key_2026"

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=False
)

CORS(app, supports_credentials=True, origins=[
    "http://127.0.0.1:5500"
])


# =========================================
# HALAMAN UTAMA API
# =========================================

@app.route("/api", methods=["GET"])
def home():
    return jsonify({
        "message": "API RentRide berhasil dijalankan"
    })


# =========================================
# MENGAMBIL DATA BBM
# =========================================

@app.route("/api/bbm", methods=["GET"])
def get_bbm():

    connection = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id_bbm, jenis_bbm, harga_per_liter
            FROM bbm
            ORDER BY id_bbm
        """)

        data_bbm = [
            dict(row) for row in cursor.fetchall()
        ]

        return jsonify(data_bbm), 200

    except Exception as e:
        return jsonify({
            "message": str(e)
        }), 500

    finally:
        if connection:
            connection.close()


# =========================================
# PENDAFTARAN PENYEWA
# =========================================

@app.route("/api/register", methods=["POST"])
def register_customer():
    connection = None

    try:
        data = request.get_json()

        nik = str(data.get("nik", "")).strip()
        nama = str(data.get("nama", "")).strip()
        no_hp = str(data.get("no_hp", "")).strip()
        alamat = str(data.get("alamat", "")).strip()

        # Validasi data
        if not all([nik, nama, no_hp, alamat]):
            return jsonify({
                "message": "Semua data wajib diisi."
            }), 400

        if not nik.isdigit() or len(nik) != 16:
            return jsonify({
                "message": "NIK harus terdiri dari 16 angka."
            }), 400

        connection = get_connection()
        cursor = connection.cursor()

        # Memeriksa apakah NIK sudah terdaftar
        cursor.execute(
            "SELECT nik FROM customer WHERE nik = ?",
            (nik,)
        )

        if cursor.fetchone():
            return jsonify({
                "message": "NIK sudah terdaftar."
            }), 409

        # Menyimpan data penyewa
        cursor.execute("""
            INSERT INTO customer (nik, nama, no_hp, alamat)
            VALUES (?, ?, ?, ?)
        """, (nik, nama, no_hp, alamat))

        connection.commit()

        return jsonify({
            "message": "Pendaftaran berhasil! Silakan masuk."
        }), 201

    except Exception as e:
        return jsonify({
            "message": str(e)
        }), 500

    finally:
        if connection:
            connection.close()

# =========================================
# REGISTER ADMIN
# =========================================


@app.route("/api/register/admin", methods=["POST"])
def register_admin():

    data = request.get_json()

    username = data.get("username")
    password = data.get("password")
    nama = data.get("nama")

    if not username or not password or not nama:
        return jsonify({
            "message": "Nama, username, dan password wajib diisi."
        }), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Memeriksa username
        cursor.execute("""
            SELECT username
            FROM admin
            WHERE username = ?
        """, (username,))

        if cursor.fetchone():
            return jsonify({
                "message": "Username sudah digunakan."
            }), 409

        # Membuat ID Admin otomatis
        cursor.execute("""
            SELECT id_admin
            FROM admin
        """)

        semua_admin = cursor.fetchall()

        nomor = 1

        for admin in semua_admin:
            angka = int(admin["id_admin"][3:])
            nomor = max(nomor, angka + 1)

        id_admin = f"ADM{nomor:02d}"

        # Mengubah password menjadi hash
        password_hash = generate_password_hash(password)

        # Menyimpan Admin
        cursor.execute("""
            INSERT INTO admin (
                id_admin,
                username,
                password_hash,
                nama
            )
            VALUES (?, ?, ?, ?)
        """, (id_admin, username, password_hash, nama))

        conn.commit()

        return jsonify({
            "message": "Registrasi Admin berhasil!",
            "user": {
                "id_admin": id_admin,
                "username": username,
                "nama": nama
            }
        }), 201

    except sqlite3.IntegrityError:
        conn.rollback()

        return jsonify({
            "message": "Data Admin gagal disimpan."
        }), 400

    finally:
        cursor.close()
        conn.close()


# =========================================
# LOGIN CUSTOMER
# =========================================

@app.route("/api/login/customer", methods=["POST"])
def login_customer():

    data = request.get_json()

    nik = data.get("nik")
    no_hp = data.get("no_hp")

    if not nik or not no_hp:
        return jsonify({
            "message": "NIK dan nomor HP wajib diisi."
        }), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT nik, nama, no_hp, alamat
            FROM customer
            WHERE nik = ? AND no_hp = ?
        """, (nik, no_hp))

        customer = cursor.fetchone()

        if not customer:
            return jsonify({
                "message": "NIK atau nomor HP salah."
            }), 401

        session.clear()

        session["role"] = "customer"
        session["user_id"] = customer[0]

        return jsonify({
            "message": "Login Customer berhasil.",
            "user": {
                "nik": customer[0],
                "nama": customer[1],
                "no_hp": customer[2],
                "alamat": customer[3]
            }
        }), 200

    finally:
        cursor.close()
        conn.close()

# =========================================
# LOGIN ADMIN
# =========================================


@app.route("/api/login/owner", methods=["POST"])
def login_owner():
    data = request.get_json()

    identity = data.get("identity")
    password = data.get("password")

    if not identity or not password:
        return jsonify({
            "message": "Username dan password wajib diisi."
        }), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT id_admin, username, password_hash, nama
            FROM admin
            WHERE username = ?
        """, (identity,))

        admin = cursor.fetchone()

        if not admin:
            return jsonify({
                "message": "Username atau password salah."
            }), 401

        if not check_password_hash(admin["password_hash"], password):
            return jsonify({
                "message": "Username atau password salah."
            }), 401

        session.clear()
        session["role"] = "owner"
        session["user_id"] = admin["id_admin"]

        return jsonify({
            "message": "Login Admin berhasil.",
            "user": {
                "id_admin": admin["id_admin"],
                "username": admin["username"],
                "nama": admin["nama"]
            }
        }), 200

    finally:
        cursor.close()
        conn.close()


# =========================================
# MENGAMBIL DATA KENDARAAN
# =========================================

@app.route("/api/vehicles", methods=["GET"])
def get_vehicles():

    connection = get_connection()
    cursor = connection.cursor()

    try:

        vehicles = []

        # Mengambil data mobil
        cursor.execute("SELECT * FROM mobil")

        for row in cursor.fetchall():
            vehicles.append({
                "id_kendaraan": row["id_kendaraan"],
                "jenis_kendaraan": "Mobil",
                "plat": row["plat_mobil"],
                "merk": row["merk"],
                "model": row["model"],
                "kapasitas_tangki": row["kapasitas_tangki"],
                "id_bbm": row["id_bbm"],
                "kapasitas_kursi": row["kapasitas_kursi"],
                "hargaSewa": row["hargaSewa"],
                "status": row["status"]
            })

        # Mengambil data motor
        cursor.execute("SELECT * FROM motor")

        for row in cursor.fetchall():
            vehicles.append({
                "id_kendaraan": row["id_kendaraan"],
                "jenis_kendaraan": "Motor",
                "plat": row["plat_motor"],
                "merk": row["merk_motor"],
                "model": row["model_motor"],
                "kapasitas_tangki": row["kapasitas_tangki"],
                "id_bbm": row["id_bbm"],
                "hargaSewa": row["hargaSewa"],
                "status": row["status"]
            })

        # Mengambil data truck
        cursor.execute("SELECT * FROM truck")

        for row in cursor.fetchall():
            vehicles.append({
                "id_kendaraan": row["id_kendaraan"],
                "jenis_kendaraan": "Truck",
                "plat": row["plat_truck"],
                "merk": row["merk"],
                "model": row["model"],
                "kapasitas": row["kapasitas"],
                "kapasitas_tangki": row["kapasitas_tangki"],
                "id_bbm": row["id_bbm"],
                "hargaSewa": row["hargaSewa"],
                "status": row["status"]
            })

        return jsonify(vehicles), 200

    except Exception as e:
        import traceback
        traceback.print_exc()

        return jsonify({
            "message": str(e),
            "error": traceback.format_exc()
        }), 500

    finally:
        if connection:
            connection.close()


# =========================================
# MENAMBAHKAN KENDARAAN
# =========================================

@app.route("/api/vehicles", methods=["POST"])
def add_vehicle():

    connection = None

    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "message": "Data kendaraan tidak ditemukan."
            }), 400

        jenis = data.get("jenis_kendaraan", "").lower()

        id_kendaraan = data.get("id_kendaraan")
        plat = data.get("plat")
        merk = data.get("merk")
        model = data.get("model")
        kapasitas_tangki = data.get("kapasitas_tangki")
        id_bbm = data.get("id_bbm")
        harga = data.get("hargaSewa")

        # Validasi data umum
        if not all([
            id_kendaraan, plat, merk, model,
            kapasitas_tangki is not None,
            id_bbm is not None,
            harga is not None
        ]):
            return jsonify({
                "message": "Semua data kendaraan wajib diisi."
            }), 400

        connection = get_connection()
        cursor = connection.cursor()

        if jenis == "mobil":

            kapasitas_kursi = data.get("kapasitas_kursi")

            if kapasitas_kursi is None:
                return jsonify({
                    "message": "Kapasitas kursi wajib diisi."
                }), 400

            cursor.execute("""
                INSERT INTO mobil (
                    id_kendaraan,
                    plat_mobil,
                    merk,
                    model,
                    kapasitas_tangki,
                    id_bbm,
                    kapasitas_kursi,
                    hargaSewa
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                id_kendaraan,
                plat,
                merk,
                model,
                float(kapasitas_tangki),
                int(id_bbm),
                int(kapasitas_kursi),
                int(harga)
            ))

        elif jenis == "motor":

            cursor.execute("""
                INSERT INTO motor (
                    id_kendaraan,
                    plat_motor,
                    merk_motor,
                    model_motor,
                    kapasitas_tangki,
                    id_bbm,
                    hargaSewa
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                id_kendaraan,
                plat,
                merk,
                model,
                float(kapasitas_tangki),
                int(id_bbm),
                int(harga)
            ))

        elif jenis == "truck":

            kapasitas = data.get("kapasitas")

            if kapasitas is None:
                return jsonify({
                    "message": "Kapasitas truck wajib diisi."
                }), 400

            cursor.execute("""
                INSERT INTO truck (
                    id_kendaraan,
                    plat_truck,
                    merk,
                    model,
                    kapasitas,
                    kapasitas_tangki,
                    id_bbm,
                    hargaSewa
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                id_kendaraan,
                plat,
                merk,
                model,
                int(kapasitas),
                float(kapasitas_tangki),
                int(id_bbm),
                int(harga)
            ))

        else:
            return jsonify({
                "message": "Jenis kendaraan tidak valid."
            }), 400

        connection.commit()

        return jsonify({
            "message": "Kendaraan berhasil ditambahkan!",
            "id_kendaraan": id_kendaraan
        }), 201

    except sqlite3.IntegrityError as e:
        if connection:
            connection.rollback()

        return jsonify({
            "message": f"Data tidak valid atau sudah terdaftar: {str(e)}"
        }), 400

    except (ValueError, TypeError) as e:
        if connection:
            connection.rollback()

        return jsonify({
            "message": f"Format data tidak valid: {str(e)}"
        }), 400

    except Exception as e:
        if connection:
            connection.rollback()

        return jsonify({
            "message": str(e)
        }), 500

    finally:
        if connection:
            connection.close()


# =========================================
# MENGUBAH DATA KENDARAAN
# =========================================

@app.route("/api/vehicles/<string:id_kendaraan>", methods=["PUT"])
def update_vehicle(id_kendaraan):

    connection = None

    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "message": "Data perubahan tidak ditemukan."
            }), 400

        harga = data.get("hargaSewa")
        status = data.get("status")

        if harga is None or not status:
            return jsonify({
                "message": "Harga sewa dan status wajib diisi."
            }), 400

        harga = int(harga)

        if harga <= 0:
            return jsonify({
                "message": "Harga sewa harus lebih dari 0."
            }), 400

        status = status.strip()

        status_valid = [
            "Tersedia",
            "Disewa",
            "Dalam Perawatan"
        ]

        if status not in status_valid:
            return jsonify({
                "message": "Status kendaraan tidak valid."
            }), 400

        connection = get_connection()
        cursor = connection.cursor()

        # Nama tabel sudah ditentukan, bukan dari input pengguna
        tabel_kendaraan = [
            ("mobil", "id_kendaraan"),
            ("motor", "id_kendaraan"),
            ("truck", "id_kendaraan")
        ]

        kendaraan_ditemukan = False

        for tabel, kolom_id in tabel_kendaraan:

            cursor.execute(
                f"SELECT {kolom_id} FROM {tabel} WHERE {kolom_id} = ?",
                (id_kendaraan,)
            )

            if cursor.fetchone():
                cursor.execute(
                    f"""
                    UPDATE {tabel}
                    SET hargaSewa = ?, status = ?
                    WHERE {kolom_id} = ?
                    """,
                    (harga, status, id_kendaraan)
                )

                kendaraan_ditemukan = True
                break

        if not kendaraan_ditemukan:
            return jsonify({
                "message": "Kendaraan tidak ditemukan."
            }), 404

        connection.commit()

        return jsonify({
            "message": "Data kendaraan berhasil diperbarui!"
        }), 200

    except (ValueError, TypeError) as e:
        if connection:
            connection.rollback()

        return jsonify({
            "message": f"Format data tidak valid: {str(e)}"
        }), 400

    except Exception as e:
        if connection:
            connection.rollback()

        return jsonify({
            "message": str(e)
        }), 500

    finally:
        if connection:
            connection.close()


# =========================================
# MENGHAPUS DATA KENDARAAN
# =========================================

@app.route("/api/vehicles/<string:id_kendaraan>", methods=["DELETE"])
def delete_vehicle(id_kendaraan):

    connection = None

    try:
        connection = get_connection()
        cursor = connection.cursor()

        tabel_kendaraan = ["mobil", "motor", "truck"]
        kendaraan_ditemukan = False

        for tabel in tabel_kendaraan:

            cursor.execute(
                f"SELECT id_kendaraan FROM {tabel} WHERE id_kendaraan = ?",
                (id_kendaraan,)
            )

            if cursor.fetchone():

                cursor.execute(
                    f"DELETE FROM {tabel} WHERE id_kendaraan = ?",
                    (id_kendaraan,)
                )

                kendaraan_ditemukan = True
                break

        if not kendaraan_ditemukan:
            return jsonify({
                "message": "Kendaraan tidak ditemukan."
            }), 404

        connection.commit()

        return jsonify({
            "message": "Kendaraan berhasil dihapus!"
        }), 200

    except sqlite3.IntegrityError as e:
        if connection:
            connection.rollback()

        return jsonify({
            "message": "Kendaraan tidak dapat dihapus karena masih digunakan dalam transaksi."
        }), 400

    except Exception as e:
        if connection:
            connection.rollback()

        return jsonify({
            "message": str(e)
        }), 500

    finally:
        if connection:
            connection.close()

# =========================================
# MENJALANKAN SERVER
# =========================================

if __name__ == "__main__":
    app.run(debug=True, port=5000)
