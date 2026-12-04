const API_BASE_URL = "http://127.0.0.1:8000";

const appointmentsBody = document.getElementById("appointmentsBody");
const dashboardMessage = document.getElementById("dashboardMessage");
const searchInput = document.getElementById("searchInput");
const statusFilter = document.getElementById("statusFilter");
const dateFilter = document.getElementById("dateFilter");
const sortSelect = document.getElementById("sortSelect");

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
    })[char]);
}

async function loadStats() {
    const response = await fetch(`${API_BASE_URL}/dashboard-stats`);
    if (!response.ok) throw new Error("Could not load dashboard statistics.");
    const stats = await response.json();
    document.getElementById("totalCount").textContent = stats.total;
    document.getElementById("pendingCount").textContent = stats.pending;
    document.getElementById("upcomingCount").textContent = stats.upcoming;
    document.getElementById("todayCount").textContent = stats.today;
}

async function loadAppointments() {
    const params = new URLSearchParams({
        search: searchInput.value.trim(),
        status: statusFilter.value,
        date: dateFilter.value,
        sort: sortSelect.value
    });

    try {
        const response = await fetch(`${API_BASE_URL}/appointments?${params}`);
        if (!response.ok) throw new Error("Could not load appointments.");
        const appointments = await response.json();
        document.getElementById("resultsCount").textContent =
            `${appointments.length} ${appointments.length === 1 ? "record" : "records"}`;

        if (!appointments.length) {
            appointmentsBody.innerHTML = '<tr><td colspan="8" class="empty-state">No appointments match your filters.</td></tr>';
            return;
        }

        appointmentsBody.innerHTML = appointments.map(item => `
            <tr>
                <td class="id-cell">#${item.id}</td>
                <td><strong>${escapeHTML(item.customer_name)} ${escapeHTML(item.customer_lastname)}</strong></td>
                <td>${escapeHTML(item.cellNo)}</td>
                <td>${escapeHTML(item.service)}</td>
                <td>R${Number(item.price).toFixed(2)}</td>
                <td><strong>${escapeHTML(item.appointment_date)}</strong><small class="table-sub">${escapeHTML(item.appointment_time)}</small></td>
                <td>${escapeHTML(new Date(item.received_at).toLocaleString())}</td>
                <td>
                    <select class="status-select status-${item.status.toLowerCase()}" data-id="${item.id}" aria-label="Status for appointment ${item.id}">
                        ${["Pending", "Confirmed", "Completed", "Cancelled"].map(status =>
                            `<option ${item.status === status ? "selected" : ""}>${status}</option>`
                        ).join("")}
                    </select>
                </td>
            </tr>
        `).join("");

        appointmentsBody.querySelectorAll(".status-select").forEach(select => {
            select.addEventListener("change", () => updateStatus(select.dataset.id, select.value));
        });
    } catch (error) {
        dashboardMessage.textContent = error.message;
    }
}

async function updateStatus(id, status) {
    dashboardMessage.textContent = "Updating appointment...";
    try {
        const response = await fetch(`${API_BASE_URL}/appointments/${id}`, {
            method: "PATCH",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ status })
        });
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || "Could not update status.");
        dashboardMessage.textContent = `Appointment #${id} is now ${status}.`;
        await Promise.all([loadAppointments(), loadStats()]);
    } catch (error) {
        dashboardMessage.textContent = error.message;
        await loadAppointments();
    }
}

async function loadNotifications() {
    try {
        const response = await fetch(`${API_BASE_URL}/notifications`);
        if (!response.ok) throw new Error("Could not load notifications.");
        const data = await response.json();
        document.getElementById("unreadBadge").textContent = data.unread;

        const container = document.getElementById("notificationsList");
        if (!data.items.length) {
            container.innerHTML = '<p class="muted">No appointment notifications yet.</p>';
            return;
        }
        container.innerHTML = data.items.map(item => `
            <article class="notification-item ${item.is_read ? "" : "unread"}">
                <span class="notification-dot"></span>
                <div>
                    <strong>${escapeHTML(item.message)}</strong>
                    <p>${escapeHTML(item.service)} · ${escapeHTML(item.appointment_date)} at ${escapeHTML(item.appointment_time)}</p>
                    <small>${escapeHTML(new Date(item.created_at).toLocaleString())}</small>
                </div>
                <span class="notification-id">#${item.appointment_id}</span>
            </article>
        `).join("");
    } catch (error) {
        document.getElementById("notificationsList").innerHTML =
            `<p class="muted">${escapeHTML(error.message)}</p>`;
    }
}

async function refreshDashboard() {
    await Promise.all([loadStats(), loadAppointments(), loadNotifications()]);
}

let searchTimer;
searchInput.addEventListener("input", () => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(loadAppointments, 250);
});
statusFilter.addEventListener("change", loadAppointments);
dateFilter.addEventListener("change", loadAppointments);
sortSelect.addEventListener("change", loadAppointments);
document.getElementById("refreshButton").addEventListener("click", refreshDashboard);
document.getElementById("clearFilters").addEventListener("click", () => {
    searchInput.value = "";
    statusFilter.value = "";
    dateFilter.value = "";
    sortSelect.value = "date_asc";
    loadAppointments();
});
document.getElementById("markReadButton").addEventListener("click", async () => {
    try {
        const response = await fetch(`${API_BASE_URL}/notifications/read-all`, { method: "PUT" });
        if (!response.ok) throw new Error("Could not mark notifications as read.");
        await loadNotifications();
    } catch (error) {
        dashboardMessage.textContent = error.message;
    }
});

refreshDashboard();
setInterval(() => {
    loadStats();
    loadNotifications();
    loadAppointments();
}, 15000);
