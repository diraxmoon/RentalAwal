
from .user import User


class Customer(User):

    def __init__(self, nik, name, phone, address):

        if not nik:
            raise ValueError("NIK harus diisi.")

        self.__nik = nik

        super().__init__(name, phone, address)

    @property
    def nik(self):
        return self.__nik

    def get_role(self):
        return "customer"

    def display_info(self):

        print(f"NIK       : {self.nik}")

        super().display_info()
