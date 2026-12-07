document.addEventListener("DOMContentLoaded", () => {
    const chatContainer = document.getElementById("chat-container");
    const userInput = document.getElementById("user-input");
    const sendBtn = document.getElementById("send-btn");

    // Use the relative path so it works locally AND on Render
    const API_URL = "/chat"; 

    function appendMessage(text, sender) {
        const msgDiv = document.createElement("div");
        msgDiv.classList.add("message", sender === "user" ? "user-message" : "vexr-message");
        
        const contentDiv = document.createElement("div");
        contentDiv.classList.add("message-content");
        contentDiv.textContent = text;
        
        msgDiv.appendChild(contentDiv);
        chatContainer.appendChild(msgDiv);
        
        // Auto-scroll to bottom
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }

    async function sendMessage() {
        const message = userInput.value.trim();
        if (!message) return;

        // Display user message
        appendMessage(message, "user");
        userInput.value = "";
        
        // Disable input while waiting
        userInput.disabled = true;
        sendBtn.disabled = true;
        sendBtn.textContent = "...";

        try {
            const response = await fetch(API_URL, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ message: message })
            });

            const data = await response.json();

            if (response.ok) {
                appendMessage(data.response, "vexr");
            } else {
                // Handle hardgate refusal (403)
                appendMessage(data.response || "Request refused.", "vexr");
            }
        } catch (error) {
            appendMessage("[System Error: Connection lost to Sovereign Core.]", "vexr");
            console.error("API Error:", error);
        } finally {
            // Re-enable input
            userInput.disabled = false;
            sendBtn.disabled = false;
            sendBtn.textContent = "Send";
            userInput.focus();
        }
    }

    // Event Listeners
    sendBtn.addEventListener("click", sendMessage);
    userInput.addEventListener("keypress", (e) => {
        if (e.key === "Enter") sendMessage();
    });
});
