const API_URL = "http://127.0.0.1:8000";

const token = localStorage.getItem("token");

if (!token) {
    window.location.href = "/ui/login.html";
}

const summarizeBtn = document.getElementById("summarizeBtn");
const fileInput = document.getElementById("audioFile");
const resultDiv = document.getElementById("result");

summarizeBtn.addEventListener("click", async () => {

    if (!fileInput.files.length) {
        alert("Please select an audio file");
        return;
    }

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);
    formData.append("language", "en");

    summarizeBtn.disabled = true;
    summarizeBtn.innerText = "Processing...";
    resultDiv.innerHTML = "";

    try {
        const response = await fetch(`${API_URL}/summarize/`, {
            method: "POST",
            headers: {
                "Authorization": "Bearer " + token
            },
            body: formData
        });

        const data = await response.json();

        if (response.ok) {

            resultDiv.innerHTML = `
                <h3>Transcript:</h3>
                <p>${data.transcript}</p>
                <h3>Summary:</h3>
                <p>${data.summary}</p>
            `;

        } else {

            // Token expired or unauthorized
            if (response.status === 401) {
                localStorage.clear();
                window.location.href = "/ui/login.html";
            } else {
                resultDiv.innerHTML = "Error: " + (data.detail || "Something went wrong");
            }
        }

    } catch (error) {
        resultDiv.innerHTML = "Server not reachable.";
        console.error(error);
    }

    summarizeBtn.disabled = false;
    summarizeBtn.innerText = "Summarize";
});