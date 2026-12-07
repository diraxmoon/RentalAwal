
document.addEventListener("DOMContentLoaded", () => {
    const customerForm = document.getElementById("registerCustomerForm");
    const ownerForm = document.getElementById("registerDashboardForm");

    if (customerForm) {
        customerForm.addEventListener("submit", registerCustomer);
    }

    if (ownerForm) {
        ownerForm.addEventListener("submit", registerAdmin);
    }
});


// =========================================
// REGISTRASI CUSTOMER
// =========================================

async function registerCustomer(event) {
    event.preventDefault();

    const data = {
        nik: document.getElementById("registerNik").value.trim(),
        nama: document.getElementById("registerNama").value.trim(),
        no_hp: document.getElementById("registerHp").value.trim(),
        alamat: document.getElementById("registerAlamat").value.trim()
    };

    if (!/^\d{16}$/.test(data.nik)) {
        toast("NIK harus terdiri dari 16 angka.");
        return;
    }

    if (!data.nama || !data.no_hp || !data.alamat) {
        toast("Semua data wajib diisi.");
        return;
    }

    try {
        const result = await postData("/register", data);

        toast(result.message || "Pendaftaran berhasil!");

        document.getElementById("registerCustomerForm").reset();

        setTimeout(() => {
            window.location.href = "login.html";
        }, 1000);

    } catch (error) {
        toast(error.message || "Registrasi penyewa gagal.");
    }
}


// =========================================
// REGISTRASI ADMIN
// =========================================

async function registerAdmin(event) {
    event.preventDefault();

    const data = {
        nama: document.getElementById("ownerNama").value.trim(),
        username: document.getElementById("ownerIdentity").value.trim(),
        password: document.getElementById("ownerPassword").value
    };

    if (!data.nama || !data.username || !data.password) {
        toast("Semua data wajib diisi.");
        return;
    }

    try {
        const result = await postData("/register/admin", data);

        toast(result.message || "Pendaftaran Admin berhasil!");

        document.getElementById("registerDashboardForm").reset();

        setTimeout(() => {
            window.location.href = "login.html";
        }, 1000);

    } catch (error) {
        toast(error.message || "Registrasi Admin gagal.");
    }
}


// =========================================
// PILIH FORM REGISTRASI
// =========================================

function showRegisterForm(role) {
    document.getElementById("registerChoice").classList.add("hidden");

    if (role === "customer") {
        document.getElementById("customerRegister").classList.remove("hidden");
    } else if (role === "owner") {
        document.getElementById("ownerRegister").classList.remove("hidden");
    }
}


// =========================================
// KEMBALI KE PILIHAN AKUN
// =========================================

function backToChoice() {
    document.getElementById("customerRegister").classList.add("hidden");
    document.getElementById("ownerRegister").classList.add("hidden");
    document.getElementById("registerChoice").classList.remove("hidden");
}
