
document.addEventListener("DOMContentLoaded", () => {
    const dashboardPage = document.getElementById("dashboardPage");

    // Jangan jalankan pada halaman yang bukan dashboard
    if (!dashboardPage) return;

    if (!checkOwner()) return;

    loadDashboard();
    loadRentalData();
});

// Memeriksa akses Pemilik Rental
function checkOwner() {
    if (!currentUser) {
        window.location.href = "login.html";
        return false;
    }

    if (
        currentUser.role !== "owner" &&
        currentUser.role !== "admin"
    ) {
        toast("Halaman ini hanya untuk Pemilik Rental.");
        window.location.href = "index.html";
        return false;
    }

    return true;
}

// Mengambil data ringkasan dashboard
async function loadDashboard() {
    try {
        const data = await getData("/dashboard");

        setText("totalKendaraan", data.total_kendaraan);
        setText("kendaraanDisewa", data.kendaraan_disewa);
        setText(
            "totalPendapatan",
            money(data.total_pendapatan)
        );

    } catch (error) {
        console.error(error);
        toast("Gagal mengambil data dashboard.");
    }
}

// Mengubah isi elemen berdasarkan ID
function setText(id, value) {
    const element = document.getElementById(id);

    if (element) {
        element.textContent = value ?? 0;
    }
}

// Mengambil seluruh transaksi rental
async function loadRentalData() {
    try {
        const result = await getData("/rentals");

        const rentals = Array.isArray(result)
            ? result
            : result.rentals || [];

        displayAllRentals(rentals);

    } catch (error) {
        console.error(error);
        toast("Gagal mengambil data transaksi.");
    }
}

// Menampilkan seluruh transaksi
function displayAllRentals(rentals) {
    const container = document.getElementById("rentalTableBody");

    if (!container) return;

    if (!rentals.length) {
        container.innerHTML = `
            <tr>
                <td colspan="6">Belum ada transaksi rental.</td>
            </tr>
        `;
        return;
    }

    container.innerHTML = rentals.map(rental => `
        <tr>
            <td>${escapeHtml(rental.id_rental)}</td>
            <td>${escapeHtml(rental.nama_customer)}</td>
            <td>${escapeHtml(rental.kendaraan)}</td>
            <td>${escapeHtml(rental.waktu_sewa)}</td>
            <td>${money(rental.total_sewa)}</td>
            <td>${escapeHtml(rental.status)}</td>
        </tr>
    `).join("");
}
