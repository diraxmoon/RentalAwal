
let vehicles = [];

document.addEventListener("DOMContentLoaded", () => {
    loadBbm();

    const jenisKendaraan = document.getElementById("jenisKendaraan");

if (jenisKendaraan) {
    jenisKendaraan.addEventListener("change", function () {
        const jenis = this.value;

        const fieldMobil = document.getElementById("fieldKapasitasKursi");
        const fieldTruck = document.getElementById("fieldKapasitasTruck");

        fieldMobil.hidden = jenis !== "mobil";
        fieldTruck.hidden = jenis !== "truck";

        document.getElementById("kapasitasKursi").required =
            jenis === "mobil";

        document.getElementById("kapasitas").required =
            jenis === "truck";
        });
    }
});


// =========================================
// 1. MEMERIKSA PERAN PENGGUNA
// =========================================

function checkRole(role) {
    if (!currentUser) {
        window.location.href = "login.html";
        return false;
    }

    if (
        currentUser.role !== role &&
        !(role === "owner" && currentUser.role === "admin")
    ) {
        toast("Kamu tidak memiliki akses ke halaman ini.");
        window.location.href = "index.html";
        return false;
    }

    return true;
}


// =========================================
// 2. MENGAMBIL DATA KENDARAAN
// =========================================

async function loadVehicles() {
    try {
        const result = await getData("/vehicles");

        vehicles = Array.isArray(result)
            ? result
            : result.vehicles || [];

        displayVehicles();

    } catch (error) {
        console.error("Gagal mengambil kendaraan:", error);
        toast(error.message || "Gagal mengambil data kendaraan.");
    }
}


// =========================================
// 3. MENAMPILKAN DAFTAR KENDARAAN
// =========================================

function displayVehicles() {
    const container = document.getElementById("vehicleList");

    if (!container) return;

    if (vehicles.length === 0) {
        container.innerHTML = `
            <div class="vehicle-empty">
                <h3>Belum ada kendaraan</h3>
                <p>Kendaraan yang tersedia akan ditampilkan di sini.</p>
            </div>
        `;
        return;
    }

    container.innerHTML = vehicles.map(vehicle => {

        const jenis = (vehicle.jenis_kendaraan || "").toLowerCase();

        const icon = jenis === "motor" ? "🏍️"
            : jenis === "truck" ? "🚚"
            : "🚗";

        const status = (vehicle.status || "").toLowerCase();

        let statusClass = "status-perawatan";

        if (status === "tersedia") {
            statusClass = "status-tersedia";
        } else if (status === "disewa") {
            statusClass = "status-disewa";
        }

        const gambar = vehicle.gambar
            ? `
                <img
                    src="${escapeHtml(vehicle.gambar)}"
                    alt="${escapeHtml(vehicle.merk)} ${escapeHtml(vehicle.model)}"
                >
            `
            : `<div class="vehicle-placeholder">${icon}</div>`;

        const id = encodeURIComponent(vehicle.id_kendaraan);

        return `
            <div class="vehicle-card">

                <div class="vehicle-image">
                    ${gambar}
                </div>

                <div class="vehicle-info">

                    <div class="vehicle-heading">

                        <span class="vehicle-type">
                            ${escapeHtml(vehicle.jenis_kendaraan)}
                        </span>

                        <span class="status ${statusClass}">
                            ${escapeHtml(vehicle.status)}
                        </span>

                    </div>

                    <h3>
                        ${escapeHtml(vehicle.merk)}
                        ${escapeHtml(vehicle.model)}
                    </h3>

                    <p class="vehicle-plate">
                        Nomor Plat: ${escapeHtml(vehicle.plat)}
                    </p>

                    <div class="vehicle-price">
                        ${money(vehicle.hargaSewa)}
                        <small>/ hari</small>
                    </div>

                    ${
                        status === "tersedia"
                        ? `
                            <button
                                class="btn btn-primary"
                                onclick="goToRental('${id}')">
                                Sewa Kendaraan
                            </button>
                        `
                        : `
                            <button class="btn btn-disabled" disabled>
                                Tidak Tersedia
                            </button>
                        `
                    }

                    ${
                        currentUser &&
                        (
                            currentUser.role === "owner" ||
                            currentUser.role === "admin"
                        )
                        ? `
                            <div class="vehicle-actions">

                                <button
                                    class="btn btn-outline"
                                    onclick="editVehicle('${id}')">
                                    Ubah
                                </button>

                                <button
                                    class="btn btn-danger"
                                    onclick="deleteVehicle('${id}')">
                                    Hapus
                                </button>

                            </div>
                        `
                        : ""
                    }

                </div>
            </div>
        `;

    }).join("");
}


// =========================================
// 4. MENUJU HALAMAN RENTAL
// =========================================

function goToRental(id) {

    if (!currentUser || currentUser.role !== "customer") {
        toast("Masuk sebagai Penyewa terlebih dahulu.");
        window.location.href = "login.html";
        return;
    }

    window.location.href =
        `rental.html?id=${encodeURIComponent(decodeURIComponent(id))}`;
}


// =========================================
// 5. MENAMBAHKAN KENDARAAN
// =========================================

async function addVehicle(event) {
    event.preventDefault();

    const jenis = document
        .getElementById("jenisKendaraan")
        .value.toLowerCase();

    const data = {
        id_kendaraan: document.getElementById("idKendaraan").value.trim(),
        jenis_kendaraan: jenis,
        plat: document.getElementById("plat").value.trim(),
        merk: document.getElementById("merk").value.trim(),
        model: document.getElementById("model").value.trim(),
        kapasitas_tangki: Number(
            document.getElementById("kapasitasTangki").value
        ),
        id_bbm: Number(
            document.getElementById("idBbm").value
        ),
        hargaSewa: Number(
            document.getElementById("hargaSewa").value
        )
    };

    // Validasi data umum
    if (
        !data.id_kendaraan ||
        !data.plat ||
        !data.merk ||
        !data.model ||
        !Number.isFinite(data.kapasitas_tangki) ||
        data.kapasitas_tangki <= 0 ||
        !Number.isInteger(data.id_bbm) ||
        data.id_bbm <= 0 ||
        !Number.isFinite(data.hargaSewa) ||
        data.hargaSewa <= 0
    ) {
        toast("Periksa kembali data kendaraan yang diisi.");
        return;
    }

    // Data tambahan mobil
    if (jenis === "mobil") {
        const kapasitasKursi = Number(
            document.getElementById("kapasitasKursi").value
        );

        if (!Number.isInteger(kapasitasKursi) || kapasitasKursi <= 0) {
            toast("Kapasitas kursi harus diisi dengan benar.");
            return;
        }

        data.kapasitas_kursi = kapasitasKursi;
    }

    // Data tambahan truck
    else if (jenis === "truck") {
        const kapasitas = Number(
            document.getElementById("kapasitas").value
        );

        if (!Number.isInteger(kapasitas) || kapasitas <= 0) {
            toast("Kapasitas truck harus diisi dengan benar.");
            return;
        }

        data.kapasitas = kapasitas;
    }

    else if (jenis !== "motor") {
        toast("Jenis kendaraan tidak valid.");
        return;
    }

    try {
        await postData("/vehicles", data);

        toast("Kendaraan berhasil ditambahkan!");

        event.target.reset();

        await loadVehicles();

    } catch (error) {
        console.error("Gagal menambahkan kendaraan:", error);
        toast(error.message || "Gagal menambahkan kendaraan.");
    }
}


// =========================================
// 6. MENGISI FORM EDIT KENDARAAN
// =========================================

function editVehicle(id) {

    const vehicle = vehicles.find(
        item =>
            String(item.id_kendaraan) === decodeURIComponent(id)
    );

    if (!vehicle) {
        toast("Data kendaraan tidak ditemukan.");
        return;
    }

    document.getElementById("idKendaraan").value =
        vehicle.id_kendaraan;

    document.getElementById("hargaSewa").value =
        vehicle.hargaSewa;

    document.getElementById("status").value =
        vehicle.status;

    document.getElementById("editVehicleForm")
        ?.scrollIntoView({ behavior: "smooth" });
}


// =========================================
// MENGAMBIL DATA BBM DARI DATABASE
// =========================================

async function loadBbm() {

    const selectBbm = document.getElementById("idBbm");

    if (!selectBbm) return;

    try {
        const dataBbm = await getData("/bbm");

        selectBbm.innerHTML = `
            <option value="">Pilih jenis BBM</option>
        `;

        dataBbm.forEach(bbm => {

            const option = document.createElement("option");

            option.value = bbm.id_bbm;

            option.textContent =
                `${bbm.jenis_bbm} - ${money(bbm.harga_per_liter)}/liter`;

            selectBbm.appendChild(option);
        });

    } catch (error) {
        console.error("Gagal mengambil data BBM:", error);

        selectBbm.innerHTML = `
            <option value="">Gagal memuat data BBM</option>
        `;

        toast("Gagal mengambil data BBM.");
    }
}

// =========================================
// 7. MEMPERBARUI KENDARAAN
// =========================================

async function updateVehicle(event, id) {
    event.preventDefault();

    const harga = Number(
        document.getElementById("hargaSewa").value
    );

    const status = document.getElementById("status").value;

    if (!Number.isFinite(harga) || harga <= 0) {
        toast("Harga sewa harus lebih dari 0.");
        return;
    }

    const data = {
        hargaSewa: harga,
        status: status
    };

    try {
        await updateData(
            `/vehicles/${encodeURIComponent(id)}`,
            data
        );

        toast("Data kendaraan berhasil diperbarui!");

        await loadVehicles();

    } catch (error) {
        console.error("Gagal memperbarui kendaraan:", error);
        toast(error.message || "Gagal memperbarui kendaraan.");
    }
}


// =========================================
// 8. MENGHAPUS KENDARAAN
// =========================================

async function deleteVehicle(id) {

    if (!confirm("Yakin ingin menghapus kendaraan ini?")) {
        return;
    }

    // ID dari tombol sudah di-encode saat ditampilkan.
    // Decode dahulu agar tidak terjadi double encoding.
    const vehicleId = decodeURIComponent(id);

    try {
        await deleteData(
            `/vehicles/${encodeURIComponent(vehicleId)}`
        );

        toast("Kendaraan berhasil dihapus!");

        await loadVehicles();

    } catch (error) {
        console.error("Gagal menghapus kendaraan:", error);
        toast(error.message || "Gagal menghapus kendaraan.");
    }
}
