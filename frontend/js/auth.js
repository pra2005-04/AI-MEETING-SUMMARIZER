const form = document.getElementById("loginForm");
const API_URL = "http://127.0.0.1:8000";

form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;
    const button = form.querySelector("button");

    button.disabled = true;
    button.innerText = "Signing in...";

    try {
        const response = await fetch(`${API_URL}/login`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ email, password })
        });

        const data = await response.json();

        if (response.ok) {

            // ✅ Store token
            localStorage.setItem("token", data.access_token);

            // ✅ Store email for dashboard
            localStorage.setItem("user", email);

            // ✅ Store role for admin check
            localStorage.setItem("role", data.role);

            // ✅ Redirect properly
            window.location.href = "/ui/dashboard.html";

        } else {
            alert(data.detail || "Invalid credentials");
        }

    } catch (error) {
        alert("Server not reachable. Is backend running?");
        console.error(error);
    }

    button.disabled = false;
    button.innerText = "Sign In";
});