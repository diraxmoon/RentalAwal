
document.addEventListener("DOMContentLoaded", () => {
    const rentalForm = document.getElementById("rentalForm");

    if (rentalForm) {
        if (!checkRenter()) return;

        rentalForm.addEventListener("submit", submitRental);

        // Mengisi ID kendaraan dari URL
        const params = new URLSearchParams(window.location.search);
        const vehicleId = params.get("id");

        const inputVehicle = document.getElementById("vehicleId");

        if (inputVehicle && vehicleId) {
            inputVehicle.value = vehicleId;
        }
    }

    const returnForm = document.getElementById("returnForm");

    if (returnForm) {
        if (!checkOwnerForRental()) return;

        returnForm.addEventListener("submit", event => {
            const idRental =
                new URLSearchParams(window.location.search).get("id");

            if (!idRental) {
                toast("ID rental tidak ditemukan.");
                return;
            }

            submitReturn(event, idRental);
        });
    }
});

// Memeriksa login Penyewa
function checkRenter() {
    if (!currentUser) {
        window.location.href = "login.html";
        return false;
    }

    if (currentUser.role !== "customer") {
        toast("Masuk sebagai Penyewa untuk melakukan rental.");
        window.location.href = "index.html";
        return false;
    }

    return true;
}

// Memeriksa akses Pemilik Rental untuk pengembalian
function checkOwnerForRental() {
    if (!currentUser) {
        window.location.href = "login.html";
        return false;
    }

    if (
        currentUser.role !== "owner" &&
        currentUser.role !== "admin"
    ) {
        toast("Tidak memiliki akses untuk memproses pengembalian.");
        window.location.href = "index.html";
        return false;
    }

    return true;
}

// Mengirim pengajuan rental
async function submitRental(event) {
    event.preventDefault();

    if (!currentUser?.nik) {
        toast("Data NIK Penyewa tidak ditemukan.");
        return;
    }

    const params = new URLSearchParams(window.location.search);

    const idKendaraan =
        document.getElementById("vehicleId")?.value ||
        params.get("id");

    const tanggalMulai =
        document.getElementById("tanggalMulai").value;

    const tanggalSelesai =
        document.getElementById("tanggalSelesai").value;

    const bbmAwal = Number(
        document.getElementById("bbmAwal").value
    );

    if (!idKendaraan || !tanggalMulai || !tanggalSelesai) {
        toast("Lengkapi data penyewaan terlebih dahulu.");
        return;
    }

    const durasi = Math.ceil(
        (
            new Date(tanggalSelesai) -
            new Date(tanggalMulai)
        ) / (1000 * 60 * 60 * 24)
    );

    if (durasi <= 0) {
        toast("Tanggal selesai harus setelah tanggal mulai.");
        return;
    }

    const data = {
        nik: currentUser.nik,
        id_kendaraan: idKendaraan,
        waktu_sewa: tanggalMulai,
        waktu_jatuh_tempo: tanggalSelesai,
        durasi_sewa: durasi,
        bbm_awal: bbmAwal
    };

    try {
        await postData("/rentals", data);

        toast("Pengajuan penyewaan berhasil!");

        window.location.href = "customer.html";

    } catch (error) {
        toast(error.message);
    }
}

// Mengirim data pengembalian
async function submitReturn(event, idRental) {
    event.preventDefault();

    const data = {
        waktu_pengembalian:
            document.getElementById("waktuPengembalian").value,

        bbm_akhir: Number(
            document.getElementById("bbmAkhir").value
        ),

        denda_keterlambatan: Number(
            document.getElementById("dendaKeterlambatan").value || 0
        ),

        kerusakan_kendaraan: Number(
            document.getElementById("kerusakanKendaraan").value || 0
        ),

        kebersihan: Number(
            document.getElementById("kebersihan").value || 0
        ),

        bbm: Number(
            document.getElementById("dendaBBM").value || 0
        ),

        tilang: Number(
            document.getElementById("tilang").value || 0
        ),

        jenis_kehilangan:
            document.getElementById("jenisKehilangan").value,

        kehilangan_barang: Number(
            document.getElementById("kehilanganBarang").value || 0
        )
    };

    try {
        await postData(
            `/rentals/${encodeURIComponent(idRental)}/return`,
            data
        );

        toast("Pengembalian berhasil diproses!");

        window.location.href = "dashboard.html";

    } catch (error) {
        toast(error.message);
    }
}
