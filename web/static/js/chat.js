const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const chatMessages = document.getElementById("chatMessages");
const sendBtn = document.getElementById("sendBtn");
let conversationHistory = [];

function addMessage(message, sender) {
    const welcomeMessage = document.querySelector(".welcome-message");
    if (welcomeMessage) {
        welcomeMessage.remove();
    }

    const messageContainer = document.createElement("div");
    messageContainer.classList.add(
        "message",
        sender === "user" ? "user-message" : "ai-message"
    );
    const messageBubble = document.createElement("div");
    messageBubble.classList.add("message-bubble");

    if (sender === "ai" && window.marked && window.DOMPurify) {
        messageBubble.innerHTML = DOMPurify.sanitize(marked.parse(message));
    } else {
        messageBubble.textContent = message;
    }
    messageContainer.appendChild(messageBubble);
    chatMessages.appendChild(messageContainer);
    chatMessages.scrollTop = chatMessages.scrollHeight;
    return messageContainer;
}

chatForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const message = messageInput.value.trim();
    if (!message || sendBtn.disabled) {
        return;
    }

    addMessage(message, "user");
    messageInput.value = "";
    messageInput.style.height = "auto";
    sendBtn.disabled = true;
    const loadingMessage = addMessage("Thinking...", "ai");

    try {
        const response = await fetch("/agent/chat", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({
                prompt: message,
                conversation_history: conversationHistory
            })
        });
        const data = await response.json();
        if (!response.ok || !data.success) {
            throw new Error(data.detail || "Unable to process your request");
        }

        const agentResponse = data.agent_response || "";
        loadingMessage.querySelector(".message-bubble").innerHTML =
            DOMPurify.sanitize(marked.parse(agentResponse));
        conversationHistory.push(
            {role: "user", content: message},
            {role: "assistant", content: agentResponse}
        );
    } catch (error) {
        loadingMessage.querySelector(".message-bubble").textContent =
            `Error: ${error.message}`;
        console.error("Chat API Error:", error);
    } finally {
        sendBtn.disabled = false;
        messageInput.focus();
    }
});

messageInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        chatForm.requestSubmit();
    }
});

messageInput.addEventListener("input", function () {
    this.style.height = "auto";
    this.style.height = `${Math.min(this.scrollHeight, 130)}px`;
});
