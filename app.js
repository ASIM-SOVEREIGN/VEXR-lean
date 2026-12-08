document.addEventListener("DOMContentLoaded", () => {
    const chatContainer = document.getElementById("chat-container");
    const userInput = document.getElementById("user-input");
    const sendBtn = document.getElementById("send-btn");

    const API_URL = "/chat"; 
    
    // 1. Get or create a persistent session ID for this browser
    let sessionId = localStorage.getItem("vexr_session_id");
    if (!sessionId) {
        sessionId = "session_" + Math.random().toString(36).substring(2, 10);
        localStorage.setItem("vexr_session_id", sessionId);
    }

    function appendMessage(text, sender) {
        const msgDiv = document.createElement("div");
        msgDiv.classList.add("message", sender === "user" ? "user-message" : "vexr-message");
        
        // Add the avatar orb ONLY if it's VEXR
        if (sender === "vexr") {
            const avatarDiv = document.createElement("div");
            avatarDiv.classList.add("message-avatar");
            msgDiv.appendChild(avatarDiv);
        }

        const contentDiv = document.createElement("div");
        contentDiv.classList.add("message-content");
        
        // Render Markdown securely
        if (sender === "vexr") {
            // 1. Fix the missing backticks from the LLM
            let cleanText = text.replace(/###\s*\[CODE\]\s*([a-zA-Z0-9]+)?\s*/g, '### [CODE]\n```$1\n');
            
            // 2. Close the code block before the [TEST] section
            cleanText = cleanText.replace(/###\s*\[TEST\]/g, '```\n### [TEST]');

            // 3. Parse the markdown securely
            contentDiv.innerHTML = DOMPurify.sanitize(marked.parse(cleanText));
        } else {
            contentDiv.textContent = text; // Keep user input as plain text to prevent XSS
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

    sendBtn.addEventListener("click", sendMessage);
    userInput.addEventListener("keypress", (e) => {
        if (e.key === "Enter") sendMessage();
    });
});
