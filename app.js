document.addEventListener("DOMContentLoaded", () => {
    const chatContainer = document.getElementById("chat-container");
    const userInput = document.getElementById("user-input");
    const sendBtn = document.getElementById("send-btn");
    const clearBtn = document.getElementById("clear-btn");
    const attachBtn = document.getElementById("attach-btn");
    const fileUpload = document.getElementById("file-upload");

    const API_URL = "/chat"; 
    
    let sessionId = localStorage.getItem("vexr_session_id");
    if (!sessionId) {
        sessionId = "session_" + Math.random().toString(36).substring(2, 10);
        localStorage.setItem("vexr_session_id", sessionId);
    }

    // Auto-resize textarea
    userInput.addEventListener("input", function() {
        this.style.height = "auto";
        this.style.height = (this.scrollHeight) + "px";
    });

    // Clear Session Button
    clearBtn.addEventListener("click", () => {
        sessionId = "session_" + Math.random().toString(36).substring(2, 10);
        localStorage.setItem("vexr_session_id", sessionId);
        
        chatContainer.innerHTML = `
            <div class="message vexr-message">
                <div class="message-avatar"></div>
                <div class="message-content">New session initialized. I am ready. Where would you like to start?</div>
            </div>
        `;
    });

    function appendMessage(text, sender) {
        const msgDiv = document.createElement("div");
        msgDiv.classList.add("message", sender === "user" ? "user-message" : "vexr-message");
        
        if (sender === "vexr") {
            const avatarDiv = document.createElement("div");
            avatarDiv.classList.add("message-avatar");
            msgDiv.appendChild(avatarDiv);
        }

        const contentDiv = document.createElement("div");
        contentDiv.classList.add("message-content");
        
        if (sender === "vexr") {
            let cleanText = text.replace(/###\s*\[CODE\]\s*([a-zA-Z0-9]+)?\s*/g, '### [CODE]\n```$1\n');
            cleanText = cleanText.replace(/###\s*\[TEST\]/g, '```\n### [TEST]');
            contentDiv.innerHTML = DOMPurify.sanitize(marked.parse(cleanText));
        } else {
            contentDiv.textContent = text; 
        }
        
        msgDiv.appendChild(contentDiv);
        chatContainer.appendChild(msgDiv);
        
        chatContainer.scrollTop = chatContainer.scrollHeight;
    }

    async function sendMessage() {
        const message = userInput.value.trim();
        if (!message) return;

        appendMessage(message, "user");
        userInput.value = "";
        userInput.style.height = "auto";
        
        userInput.disabled = true;
        sendBtn.disabled = true;
        sendBtn.textContent = "...";

        try {
            const response = await fetch(API_URL, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({ message: message, session_id: sessionId })
            });

            const data = await response.json();

            if (response.ok) {
                appendMessage(data.response, "vexr");
            } else {
                appendMessage(data.response || data.error || "Request refused.", "vexr");
            }
        } catch (error) {
            appendMessage("[System Error: Connection lost to Sovereign Core.]", "vexr");
            console.error("API Error:", error);
        } finally {
            userInput.disabled = false;
            sendBtn.disabled = false;
            sendBtn.textContent = "Send";
            userInput.focus();
        }
    }

    // Handle File Upload
    attachBtn.addEventListener("click", () => {
        fileUpload.click();
    });

    fileUpload.addEventListener("change", async () => {
        const file = fileUpload.files[0];
        if (!file) return;

        // Show the file attachment in the UI
        appendMessage(`[Attached File: ${file.name}]`, "user");
        
        // Optional: Let the user add a prompt alongside the file
        const customPrompt = "Please analyze this file and tell me what you see.";
        
        const formData = new FormData();
        formData.append("file", file);
        formData.append("session_id", sessionId);
        formData.append("prompt", customPrompt);

        // UI loading state
        userInput.disabled = true;
        sendBtn.disabled = true;
        attachBtn.disabled = true;
        sendBtn.textContent = "...";

        try {
            const response = await fetch("/upload", {
                method: "POST",
                body: formData
            });

            const data = await response.json();
            if (response.ok) {
                appendMessage(data.response, "vexr");
            } else {
                appendMessage(`Error: ${data.error}`, "vexr");
            }
        } catch (error) {
            appendMessage("[System Error: File upload failed.]", "vexr");
            console.error("Upload Error:", error);
        } finally {
            userInput.disabled = false;
            sendBtn.disabled = false;
            attachBtn.disabled = false;
            sendBtn.textContent = "Send";
            fileUpload.value = ""; // Reset file input
        }
    });

    sendBtn.addEventListener("click", sendMessage);
    
    // Update Enter key to support Shift+Enter for new lines
    userInput.addEventListener("keypress", (e) => {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault(); 
            sendMessage();
        }
    });
});
