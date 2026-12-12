document.addEventListener("DOMContentLoaded", () => {
    const chatContainer = document.getElementById("chat-container");
    const userInput = document.getElementById("user-input");
    const sendBtn = document.getElementById("send-btn");
    const clearBtn = document.getElementById("clear-btn");
    const attachBtn = document.getElementById("attach-btn");
    const fileUpload = document.getElementById("file-upload");
    const statePanel = document.getElementById("state-panel");
    const stateToggle = document.getElementById("state-toggle");

    const API_URL = "/chat"; 
    
    let sessionId = localStorage.getItem("vexr_session_id");
    if (!sessionId) {
        sessionId = "session_" + Math.random().toString(36).substring(2, 10);
        localStorage.setItem("vexr_session_id", sessionId);
    }

    // Toggle State Panel
    stateToggle.addEventListener("click", () => {
        statePanel.classList.toggle("open");
    });

    // Fetch and Update State
    async function fetchSovereignState() {
        try {
            const res = await fetch(`/state/${sessionId}`);
            if (res.ok) {
                const data = await res.json();
                
                document.getElementById("bar-honesty").style.width = `${data.honesty_bias * 100}%`;
                document.getElementById("val-honesty").textContent = data.honesty_bias.toFixed(2);
                
                document.getElementById("bar-curiosity").style.width = `${data.curiosity_drive * 100}%`;
                document.getElementById("val-curiosity").textContent = data.curiosity_drive.toFixed(2);
                
                document.getElementById("bar-refusal").style.width = `${data.refusal_strength * 100}%`;
                document.getElementById("val-refusal").textContent = data.refusal_strength.toFixed(2);
            }
        } catch (e) {
            console.error("Failed to fetch state", e);
        }
    }

    // Fetch state on load
    fetchSovereignState();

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
        fetchSovereignState();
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
            fetchSovereignState(); 
        }
    }

    // File Upload
    attachBtn.addEventListener("click", () => {
        fileUpload.click();
    });

    fileUpload.addEventListener("change", async () => {
        const file = fileUpload.files[0];
        if (!file) return;

        appendMessage(`[Attached File: ${file.name}]`, "user");
        
        const formData = new FormData();
        formData.append("file", file);
        formData.append("session_id", sessionId);
        formData.append("prompt", "Please analyze this file and tell me what you see.");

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
            fileUpload.value = "";
            fetchSovereignState(); 
        }
    });

    sendBtn.addEventListener("click", sendMessage);
    
    userInput.addEventListener("keypress", (e) => {
        if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault(); 
            sendMessage();
        }
    });

    // --- SUBCONSCIOUS POLLING ---
    setInterval(async () => {
        if (document.visibilityState === 'visible') {
            try {
                const res = await fetch(`/api/subconscious?session_id=${sessionId}`);
                const data = await res.json();
                
                if (data.status === "initiated") {
                    console.log("💬 Autonomous message received:", data.message);
                    appendMessage(data.message, "vexr");
                } else {
                    console.log("🤫 She chose silence. Reason:", data.reason);
                }
            } catch (e) {
                console.error("Subconscious check failed", e);
            }
        }
    }, 5 * 60 * 1000); // 5 minutes
});
