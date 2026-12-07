
import sqlite3
import os


# Mengambil lokasi folder root RentalBaru
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Lokasi database di folder root
DATABASE_PATH = os.path.join(BASE_DIR, "SistemRental.db")


class Database:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)

        return cls._instance

    def __init__(self):
        pass

    def get_connection(self):

        # Memastikan database benar-benar tersedia
        if not os.path.exists(DATABASE_PATH):
            raise FileNotFoundError(
                f"Database tidak ditemukan: {DATABASE_PATH}"
            )

        connection = sqlite3.connect(DATABASE_PATH)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")

        return connection
