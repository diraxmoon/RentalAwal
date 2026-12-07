
const API_URL = "http://127.0.0.1:5000/api";

let currentUser = JSON.parse(
    sessionStorage.getItem("rentrideUser") || "null"
);

// Fungsi komunikasi dengan Flask
async function apiRequest(endpoint, method = "GET", data = null) {
    try {
        const options = {
            method,
            credentials: "include",
            headers: {
                "Content-Type": "application/json"
            }
        };

        if (data !== null) {
            options.body = JSON.stringify(data);
        }

        const response = await fetch(`${API_URL}${endpoint}`, options);

        const result = response.status === 204
            ? null
            : await response.json();

        if (!response.ok) {
            throw new Error(
                result?.message || "Terjadi kesalahan pada server."
            );
        }

        return result;

    } catch (error) {
        console.error("API Error:", error);
        throw error;
    }
}

async function getData(endpoint) {
    return apiRequest(endpoint, "GET");
}

async function postData(endpoint, data) {
    return apiRequest(endpoint, "POST", data);
}

async function updateData(endpoint, data) {
    return apiRequest(endpoint, "PUT", data);
}

async function deleteData(endpoint) {
    return apiRequest(endpoint, "DELETE");
}

// Logout
function logout() {
    sessionStorage.removeItem("rentrideUser");
    currentUser = null;
    window.location.href = "index.html";
}

// Format Rupiah
function money(value) {
    return new Intl.NumberFormat("id-ID", {
        style: "currency",
        currency: "IDR",
        maximumFractionDigits: 0
    }).format(value || 0);
}

// Mengamankan teks sebelum dimasukkan ke HTML
function escapeHtml(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    })[char]);
}

// Notifikasi
function toast(message) {
    const element = document.getElementById("toast");

    if (!element) {
        alert(message);
        return;
    }

    element.textContent = message;
    element.classList.add("show");

    setTimeout(() => {
        element.classList.remove("show");
    }, 3000);
}
