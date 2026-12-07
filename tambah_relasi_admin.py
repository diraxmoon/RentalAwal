
import sqlite3
import shutil
from pathlib import Path
from datetime import datetime

# Lokasi database
folder_project = Path(__file__).resolve().parent
db_path = folder_project / "SistemRental.db"

# Pastikan database tersedia
if not db_path.exists():
    raise FileNotFoundError("SistemRental.db tidak ditemukan!")

# Backup database sebelum perubahan
waktu = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_path = folder_project / f"SistemRental_backup_{waktu}.db"

shutil.copy2(db_path, backup_path)
print(f"Backup berhasil: {backup_path.name}")

# Hubungkan ke database
conn = sqlite3.connect(db_path)
conn.execute("PRAGMA foreign_keys = ON")

try:
    cursor = conn.cursor()

    # Pastikan tabel admin tersedia
    cursor.execute("""
        SELECT name FROM sqlite_master
        WHERE type = 'table' AND name = 'admin'
    """)

    if cursor.fetchone() is None:
        raise Exception("Tabel admin tidak ditemukan!")

    # Tabel yang akan ditambahkan relasi Admin
    tabel_kendaraan = ["mobil", "motor", "truck", "rental"]

    for tabel in tabel_kendaraan:

        cursor.execute(f"PRAGMA table_info({tabel})")
        kolom = [data[1] for data in cursor.fetchall()]

        if "id_admin" not in kolom:
            cursor.execute(f"""
                ALTER TABLE {tabel}
                ADD COLUMN id_admin TEXT
                REFERENCES admin(id_admin)
            """)

            print(f"Kolom id_admin berhasil ditambahkan ke {tabel}")
        else:
            print(f"Kolom id_admin sudah tersedia di {tabel}")

    conn.commit()

    print("\nRelasi kepemilikan Admin berhasil ditambahkan!")

    # Tampilkan Admin yang tersedia
    cursor.execute("SELECT id_admin, username FROM admin")
    print("\nDaftar Admin:")

    for admin in cursor.fetchall():
        print(f"ID: {admin[0]} | Username: {admin[1]}")

    # Tampilkan jumlah data lama yang belum memiliki Admin
    for tabel in tabel_kendaraan:
        cursor.execute(
            f"SELECT COUNT(*) FROM {tabel} WHERE id_admin IS NULL"
        )
        jumlah = cursor.fetchone()[0]
        print(f"{tabel}: {jumlah} data belum memiliki Admin")

except Exception as e:
    conn.rollback()
    print("Terjadi kesalahan:", e)

finally:
    conn.close()
