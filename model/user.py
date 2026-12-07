
from abc import ABC, abstractmethod


class User(ABC):

    def __init__(self, name, phone, address):

        if not name:
            raise ValueError("Nama harus diisi.")

        if not phone:
            raise ValueError("Nomor HP harus diisi.")

        if not address:
            raise ValueError("Alamat harus diisi.")

        self.__name = name
        self.__phone = phone
        self.__address = address

    @property
    def name(self):
        return self.__name

    @property
    def phone(self):
        return self.__phone

    @property
    def address(self):
        return self.__address

    @abstractmethod
    def get_role(self):
        pass

    def display_info(self):
        print(f"Nama      : {self.name}")
        print(f"Nomor HP  : {self.phone}")
        print(f"Alamat    : {self.address}")
