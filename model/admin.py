
from .user import User


class Admin(User):

    def __init__(
        self,
        id_admin,
        username,
        name,
        phone,
        rental_name,
        address
    ):

        if not id_admin:
            raise ValueError("ID Admin harus diisi.")

        if not username:
            raise ValueError("Username harus diisi.")

        if not rental_name:
            raise ValueError("Nama rental harus diisi.")

        self.__id_admin = id_admin
        self.__username = username
        self.__rental_name = rental_name

        super().__init__(name, phone, address)

    @property
    def id_admin(self):
        return self.__id_admin

    @property
    def username(self):
        return self.__username

    @property
    def rental_name(self):
        return self.__rental_name

    def get_role(self):
        return "admin"

    def display_info(self):

        print(f"ID Admin    : {self.id_admin}")
        print(f"Username    : {self.username}")
        print(f"Nama Rental : {self.rental_name}")

        super().display_info()
