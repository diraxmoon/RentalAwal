
// =========================================
// PILIHAN FORM LOGIN
// =========================================

function showLoginForm(role) {
    document.getElementById("loginChoice")
        .classList.add("hidden");

    if (role === "customer") {
        document.getElementById("customerLogin")
            .classList.remove("hidden");
    } else if (role === "owner") {
        document.getElementById("ownerLogin")
            .classList.remove("hidden");
    }
}

function backToLoginChoice() {
    document.getElementById("customerLogin")
        .classList.add("hidden");

    document.getElementById("ownerLogin")
        .classList.add("hidden");

    document.getElementById("loginChoice")
        .classList.remove("hidden");
}


// =========================================
// MENJALANKAN FORM LOGIN
// =========================================

document.addEventListener("DOMContentLoaded", () => {

    // Jika sudah login, arahkan sesuai peran
    if (currentUser) {
        redirectByRole(currentUser.role);
        return;
    }

    // Form login penyewa
    const customerForm = document.getElementById("loginCustomerForm");

    if (customerForm) {
        customerForm.addEventListener("submit", loginCustomer);
    }

    // Form login pemilik rental
    const ownerForm = document.getElementById("loginOwnerForm");

    if (ownerForm) {
        ownerForm.addEventListener("submit", loginOwner);
    }

});


// =========================================
// LOGIN PENYEWA
// =========================================

async function loginCustomer(event) {
    event.preventDefault();

    const nik = document.getElementById("customerIdentity")
        .value.trim();

    const no_hp = document.getElementById("customerPhone")
        .value.trim();

    if (!nik || !no_hp) {
        toast("NIK dan nomor telepon wajib diisi!");
        return;
    }

    try {
        const result = await postData("/login/customer", {
            nik,
            no_hp
        });

        if (!result.user) {
            throw new Error("Data penyewa tidak ditemukan.");
        }

        currentUser = {
            ...result.user,
            role: "customer"
        };

        sessionStorage.setItem(
            "rentrideUser",
            JSON.stringify(currentUser)
        );

        toast("Berhasil masuk sebagai penyewa!");

        redirectByRole("customer");

    } catch (error) {
        toast(error.message || "Login penyewa gagal!");
    }
}


// =========================================
// LOGIN PEMILIK RENTAL
// =========================================

async function loginOwner(event) {
    event.preventDefault();

    const identity = document.getElementById("ownerIdentity")
        .value.trim();

    const password = document.getElementById("ownerPassword")
        .value;

    if (!identity || !password) {
        toast("Username/email dan password wajib diisi!");
        return;
    }

    try {
        const result = await postData("/login/owner", {
            identity,
            password
        });

        if (!result.user) {
            throw new Error("Data pemilik tidak ditemukan.");
        }

        currentUser = {
            ...result.user,
            role: "owner"
        };

        sessionStorage.setItem(
            "rentrideUser",
            JSON.stringify(currentUser)
        );

        toast("Berhasil masuk sebagai pemilik!");

        redirectByRole("owner");

    } catch (error) {
        toast(error.message || "Login pemilik gagal!");
    }
}


// =========================================
// PENGARAHAN HALAMAN
// =========================================

function redirectByRole(role) {

    if (role === "customer") {
        window.location.href = "customer.html";

    } else if (role === "owner" || role === "admin") {
        window.location.href = "dashboard.html";

    } else {
        sessionStorage.removeItem("rentrideUser");
        currentUser = null;
    }
}
