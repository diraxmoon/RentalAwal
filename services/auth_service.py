
import sqlite3
import uuid

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from model.database import Database


class AuthService:

    def __init__(self):
        self.db = Database()

    # =================================
    # PENDAFTARAN CUSTOMER
    # =================================

    def register_customer(
        self, nik, nama, no_hp, alamat, password
    ):

        if not all([nik, nama, no_hp, alamat, password]):
            raise ValueError("Semua data wajib diisi.")

        if len(nik) != 16 or not nik.isdigit():
            raise ValueError("NIK harus terdiri dari 16 angka.")

        password_hash = generate_password_hash(password)

        try:
            with self.db.get_connection() as conn:

                conn.execute("""
                    INSERT INTO customer
                    (nik, nama, no_hp, alamat, password_hash)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    nik,
                    nama,
                    no_hp,
                    alamat,
                    password_hash
                ))

            return {
                "message": "Pendaftaran penyewa berhasil!"
            }

        except sqlite3.IntegrityError:
            raise ValueError("NIK sudah terdaftar.")

    # =================================
    # PENDAFTARAN ADMIN
    # =================================

    def register_admin(
        self,
        nama,
        username,
        password,
        no_hp,
        nama_rental,
        alamat
    ):

        if not all([
            nama, username, password,
            no_hp, nama_rental, alamat
        ]):
            raise ValueError("Semua data wajib diisi.")

        id_admin = "ADM" + uuid.uuid4().hex[:8].upper()

        password_hash = generate_password_hash(password)

        try:
            with self.db.get_connection() as conn:

                conn.execute("""
                    INSERT INTO admin (
                        id_admin,
                        username,
                        password_hash,
                        nama,
                        no_hp,
                        nama_rental,
                        alamat
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    id_admin,
                    username,
                    password_hash,
                    nama,
                    no_hp,
                    nama_rental,
                    alamat
                ))

            return {
                "message": "Pendaftaran admin berhasil!"
            }

        except sqlite3.IntegrityError:
            raise ValueError("Username sudah digunakan.")

    # =================================
    # LOGIN CUSTOMER
    # =================================

    def login_customer(self, nik, password):

        with self.db.get_connection() as conn:

            customer = conn.execute("""
                SELECT nik, nama, no_hp, alamat, password_hash
                FROM customer
                WHERE nik = ?
            """, (nik,)).fetchone()

        if customer is None:
            raise ValueError("Akun penyewa tidak ditemukan.")

        if not customer["password_hash"] or not check_password_hash(
            customer["password_hash"], password
        ):
            raise ValueError("Password penyewa salah.")

        return {
            "nik": customer["nik"],
            "nama": customer["nama"],
            "no_hp": customer["no_hp"],
            "alamat": customer["alamat"],
            "role": "customer"
        }

    # =================================
    # LOGIN ADMIN
    # =================================

    def login_admin(self, username, password):

        with self.db.get_connection() as conn:

            admin = conn.execute("""
                SELECT
                    id_admin,
                    username,
                    nama,
                    no_hp,
                    nama_rental,
                    alamat,
                    password_hash
                FROM admin
                WHERE username = ?
            """, (username,)).fetchone()

        if admin is None:
            raise ValueError("Akun admin tidak ditemukan.")

        if not admin["password_hash"] or not check_password_hash(
            admin["password_hash"], password
        ):
            raise ValueError("Password admin salah.")

        return {
            "id_admin": admin["id_admin"],
            "username": admin["username"],
            "nama": admin["nama"],
            "no_hp": admin["no_hp"],
            "nama_rental": admin["nama_rental"],
            "alamat": admin["alamat"],
            "role": "admin"
        }
