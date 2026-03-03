const form = document.getElementById("loginForm");
const API_URL = "http://127.0.0.1:8000";

form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value.trim();
    const button = form.querySelector("button");

    if (!email || !password) {
        alert("Please enter email and password");
        return;
    }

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

            // Store auth data
            localStorage.setItem("token", data.access_token);
            localStorage.setItem("user", email);
            localStorage.setItem("role", data.role);

            window.location.href = "/ui/dashboard.html";

        } else {
            alert(data.detail || "Invalid credentials");
        }

    } catch (error) {
        alert("Cannot connect to server");
        console.error(error);
    }

    button.disabled = false;
    button.innerText = "Sign In";
});