const API_URL = "http://127.0.0.1:8000";

document.addEventListener("DOMContentLoaded", () => {

    const token = localStorage.getItem("token");
    const role = localStorage.getItem("role");

    // 🔒 Protect page (Not logged in)
    if (!token) {
        window.location.href = "/ui/login.html";
        return;
    }

    // 🔒 Only admin allowed
    if (role !== "admin") {
        alert("Access denied. Admin only.");
        window.location.href = "/ui/dashboard.html";
        return;
    }

    loadUsers(token);
});

async function loadUsers(token) {

    const table = document.getElementById("usersTable");

    table.innerHTML = `
        <tr>
            <td colspan="3" class="empty">Loading users...</td>
        </tr>
    `;

    try {
        const response = await fetch(`${API_URL}/admin/users`, {
            method: "GET",
            headers: {
                "Authorization": "Bearer " + token,
                "Content-Type": "application/json"
            }
        });

        const data = await response.json();

        // 🔒 If token expired or invalid
        if (response.status === 401) {
            localStorage.clear();
            alert("Session expired. Please login again.");
            window.location.href = "/ui/login.html";
            return;
        }

        // 🔒 If user not admin
        if (response.status === 403) {
            alert("You are not authorized to access this page.");
            window.location.href = "/ui/dashboard.html";
            return;
        }

        if (!response.ok) {
            table.innerHTML = `
                <tr>
                    <td colspan="3" class="empty">
                        ${data.detail || "Error loading users"}
                    </td>
                </tr>
            `;
            return;
        }

        if (data.length === 0) {
            table.innerHTML = `
                <tr>
                    <td colspan="3" class="empty">No users found</td>
                </tr>
            `;
            return;
        }

        // Clear table before inserting rows
        table.innerHTML = "";

        data.forEach(user => {
            const row = document.createElement("tr");

            row.innerHTML = `
                <td>${user.email}</td>
                <td>${user.role}</td>
                <td>${new Date(user.created_at).toLocaleString()}</td>
            `;

            table.appendChild(row);
        });

    } catch (error) {
        table.innerHTML = `
            <tr>
                <td colspan="3" class="empty">
                    Cannot reach server
                </td>
            </tr>
        `;
        console.error(error);
    }
}

function logout() {
    localStorage.clear();
    window.location.href = "/ui/login.html";
}