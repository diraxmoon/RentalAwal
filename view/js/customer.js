
document.addEventListener("DOMContentLoaded", () => {
    const registerForm = document.getElementById("registerForm");

    if (registerForm) {
        registerForm.addEventListener(
            "submit",
            registerCustomer
        );
    }

    const rentalHistory = document.getElementById("rentalHistory");

    if (rentalHistory) {
        if (!checkCustomer()) return;

        loadMyRentals();
    }

    const profileContainer = document.getElementById("customerProfile");

    if (profileContainer) {
        if (!checkCustomer()) return;

        loadCustomerProfile();
    }
});

// Memeriksa login customer
function checkCustomer() {
    if (!currentUser) {
        window.location.href = "login.html";
        return false;
    }

    if (currentUser.role !== "customer") {
        toast("Halaman ini hanya untuk Penyewa.");
        window.location.href = "index.html";
        return false;
    }

    return true;
}

// Mendaftarkan customer
async function registerCustomer(event) {
    event.preventDefault();

    const data = {
        nik: document.getElementById("nik").value.trim(),
        nama: document.getElementById("nama").value.trim(),
        no_hp: document.getElementById("noHp").value.trim(),
        alamat: document.getElementById("alamat").value.trim()
    };

    if (!data.nik || !data.nama || !data.no_hp || !data.alamat) {
        toast("Lengkapi semua data customer.");
        return;
    }

    try {
        await postData("/customers", data);

        toast("Pendaftaran customer berhasil!");

        event.target.reset();

    } catch (error) {
        toast(error.message);
    }
}

// Mengambil data customer
async function loadCustomerProfile() {
    if (!currentUser?.nik) return;

    try {
        const customer = await getData(
            `/customers/${encodeURIComponent(currentUser.nik)}`
        );

        const container = document.getElementById("customerProfile");

        if (!container) return;

        container.innerHTML = `
            <h3>Profil Penyewa</h3>
            <p>NIK: ${escapeHtml(customer.nik)}</p>
            <p>Nama: ${escapeHtml(customer.nama)}</p>
            <p>Nomor HP: ${escapeHtml(customer.no_hp)}</p>
            <p>Alamat: ${escapeHtml(customer.alamat)}</p>
        `;

    } catch (error) {
        toast("Gagal mengambil profil customer.");
        console.error(error);
    }
}

// Mengambil riwayat rental customer
async function loadMyRentals() {
    if (!currentUser?.nik) return;

    try {
        const result = await getData(
            `/rentals/customer/${encodeURIComponent(currentUser.nik)}`
        );

        const rentals = Array.isArray(result)
            ? result
            : result.rentals || [];

        displayRentalRecords(rentals);

    } catch (error) {
        console.error(error);
        toast("Gagal mengambil riwayat penyewaan.");
    }
}

// Menampilkan riwayat rental
function displayRentalRecords(rentals) {
    const container = document.getElementById("rentalHistory");

    if (!container) return;

    if (!rentals.length) {
        container.innerHTML = "<p>Belum ada riwayat penyewaan.</p>";
        return;
    }

    container.innerHTML = rentals.map(rental => `
        <div class="rental-card">
            <h3>ID Rental: ${escapeHtml(rental.id_rental)}</h3>
            <p>Kendaraan: ${escapeHtml(rental.kendaraan)}</p>
            <p>Tanggal mulai: ${escapeHtml(rental.waktu_sewa)}</p>
            <p>Jatuh tempo: ${escapeHtml(rental.waktu_jatuh_tempo)}</p>
            <p>Durasi: ${escapeHtml(rental.durasi_sewa)} hari</p>
            <p>Total sewa: ${money(rental.total_sewa)}</p>
            <p>Status: ${escapeHtml(rental.status)}</p>
        </div>
    `).join("");
}
