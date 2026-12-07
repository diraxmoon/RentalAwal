
import sqlite3
import shutil
from pathlib import Path
from datetime import datetime
from werkzeug.security import generate_password_hash


BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "SistemRental.db"


def migrasi_database():

    if not DATABASE_PATH.exists():
        raise FileNotFoundError("Database tidak ditemukan.")

    # Backup database
    waktu = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = BASE_DIR / f"SistemRental_backup_{waktu}.db"

    shutil.copy2(DATABASE_PATH, backup)

    print("Backup berhasil:", backup.name)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        cursor = connection.cursor()

        # =================================
        # 1. MENYESUAIKAN TABEL ADMIN
        # =================================

        kolom_admin = {
            row[1]
            for row in cursor.execute(
                "PRAGMA table_info(admin)"
            ).fetchall()
        }

        # Mengganti nama password menjadi password_hash
        if "password" in kolom_admin and "password_hash" not in kolom_admin:

            cursor.execute("""
                ALTER TABLE admin
                RENAME COLUMN password TO password_hash
            """)

            # Mengamankan password admin lama
            data_admin = cursor.execute("""
                SELECT id_admin, password_hash
                FROM admin
            """).fetchall()

            for id_admin, password in data_admin:

                if password:
                    password_aman = generate_password_hash(password)

                    cursor.execute("""
                        UPDATE admin
                        SET password_hash = ?
                        WHERE id_admin = ?
                    """, (password_aman, id_admin))

            print("Password admin berhasil di-hash.")

        # Menambahkan informasi usaha rental
        kolom_tambahan = {
            "no_hp": "TEXT",
            "nama_rental": "TEXT",
            "alamat": "TEXT"
        }

        for nama_kolom, tipe in kolom_tambahan.items():

            if nama_kolom not in kolom_admin:

                cursor.execute(f"""
                    ALTER TABLE admin
                    ADD COLUMN {nama_kolom} {tipe}
                """)

                print(f"Kolom {nama_kolom} ditambahkan.")

        # Memastikan username unik
        cursor.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            idx_admin_username
            ON admin(username)
        """)

        # =================================
        # 2. MENYESUAIKAN TABEL CUSTOMER
        # =================================

        kolom_customer = {
            row[1]
            for row in cursor.execute(
                "PRAGMA table_info(customer)"
            ).fetchall()
        }

        if "password_hash" not in kolom_customer:

            cursor.execute("""
                ALTER TABLE customer
                ADD COLUMN password_hash TEXT
            """)

            print("Kolom password_hash customer ditambahkan.")

        # =================================
        # 3. RELASI ADMIN DAN KENDARAAN
        # =================================

        for tabel in ["mobil", "motor", "truck"]:

            kolom = {
                row[1]
                for row in cursor.execute(
                    f"PRAGMA table_info({tabel})"
                ).fetchall()
            }

            if "id_admin" not in kolom:

                cursor.execute(f"""
                    ALTER TABLE {tabel}
                    ADD COLUMN id_admin TEXT
                    REFERENCES admin(id_admin)
                """)

                print(f"Relasi admin ditambahkan ke {tabel}.")

            cursor.execute(f"""
                CREATE INDEX IF NOT EXISTS
                idx_{tabel}_admin
                ON {tabel}(id_admin)
            """)

        # =================================
        # 4. RELASI ADMIN DAN TRANSAKSI
        # =================================

        kolom_rental = {
            row[1]
            for row in cursor.execute(
                "PRAGMA table_info(rental)"
            ).fetchall()
        }

        if "id_admin" not in kolom_rental:

            cursor.execute("""
                ALTER TABLE rental
                ADD COLUMN id_admin TEXT
                REFERENCES admin(id_admin)
            """)

            print("Relasi admin ditambahkan ke rental.")

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_rental_admin
            ON rental(id_admin)
        """)

        connection.commit()

        print("\n================================")
        print("MIGRASI DATABASE BERHASIL!")
        print("================================")

    except Exception as error:

        connection.rollback()

        print("Migrasi gagal:", error)
        raise

    finally:
        connection.close()


if __name__ == "__main__":
    migrasi_database()
