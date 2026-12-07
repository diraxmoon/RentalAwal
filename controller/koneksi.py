
import os
import sys

# Mengambil folder root RentalBaru
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Memasukkan root ke Python path
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from model.database import Database

db = Database()


def get_connection():
    return db.get_connection()


# Pengujian koneksi database
if __name__ == "__main__":

    connection = get_connection()

    print("Koneksi database berhasil!")
    print("Lokasi database:", os.path.join(BASE_DIR, "SistemRental.db"))

    cursor = connection.cursor()

    cursor.execute("""
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        AND name NOT LIKE 'sqlite_%'
    """)

    print("\nDaftar tabel dalam database:")

    tables = cursor.fetchall()

    if tables:
        for row in tables:
            print("-", row["name"])
    else:
        print("Tidak ada tabel ditemukan!")

        print("\nStruktur tabel kendaraan:")

    for table in ["mobil", "motor", "truck"]:
        print(f"\n--- Tabel {table} ---")

        cursor.execute(f"PRAGMA table_info({table})")

        for column in cursor.fetchall():
            print(
                "Nama:", column["name"],
                "| Tipe:", column["type"],
                "| Primary Key:", column["pk"]
            )

        cursor.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name=?",
            (table,)
        )

        result = cursor.fetchone()

        if result:
            print("\nSQL:", result["sql"])

    print("\nStruktur tabel BBM:")

    cursor.execute("PRAGMA table_info(bbm)")

    for row in cursor.fetchall():
        print(dict(row))

    print("\nData dalam tabel BBM:")

    cursor.execute("SELECT * FROM bbm")

    for row in cursor.fetchall():
        print(dict(row))

    connection.close()
