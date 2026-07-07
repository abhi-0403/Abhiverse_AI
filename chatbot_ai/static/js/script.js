const sendButton = document.getElementById("send-btn");
const userInput = document.getElementById("user-input");
const chatBox = document.getElementById("chat-box");

sendButton.addEventListener("click", sendMessage);

userInput.addEventListener("keypress", function (event) {
    if (event.key === "Enter") {
        sendMessage();
    }
});

async function sendMessage() {

    const message = userInput.value.trim();

    if (message === "") return;

    // Display User Message
    chatBox.innerHTML += `
        <div class="message message--user">
            <div class="message-avatar message-avatar--user">
                <svg viewBox="0 0 24 24" width="14" height="14" fill="none">
                    <circle cx="12" cy="8" r="3.4" stroke="currentColor" stroke-width="1.6"/>
                    <path d="M5 19.2c1.2-3.8 3.9-5.7 7-5.7s5.8 1.9 7 5.7"
                          stroke="currentColor"
                          stroke-width="1.6"
                          stroke-linecap="round"/>
                </svg>
            </div>

            <div class="message-body">
                <span class="message-sender">You</span>
                <div class="message-bubble">${message}</div>
            </div>
        </div>
    `;

    userInput.value = "";
    chatBox.scrollTop = chatBox.scrollHeight;

    try {

        const response = await fetch("/chat/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                message: message
            })
        });

        if (!response.ok) {
            throw new Error("Server Error");
        }

        // IMPORTANT
        const reader = response.body.getReader();
        const decoder = new TextDecoder();

        // Create Empty AI Bubble
        chatBox.innerHTML += `
            <div class="message message--ai">

                <div class="message-avatar message-avatar--ai">
                    <svg viewBox="0 0 24 24" width="14" height="14" fill="currentColor">
                        <path d="M12 2L13.9 9.1L21 11L13.9 12.9L12 20L10.1 12.9L3 11L10.1 9.1L12 2Z"/>
                    </svg>
                </div>

                <div class="message-body">

                    <span class="message-sender">
                        Abhiverse AI
                    </span>

                    <div class="message-bubble" id="current-response"></div>

                </div>

            </div>
        `;

        const responseBubble = document.getElementById("current-response");

        while (true) {

            const { value, done } = await reader.read();

            if (done) break;

            const chunk = decoder.decode(value, { stream: true });

            responseBubble.innerHTML += chunk;

            chatBox.scrollTop = chatBox.scrollHeight;

        }

        responseBubble.removeAttribute("id");

    }

    catch (error) {

        chatBox.innerHTML += `
            <div class="message message--ai">

                <div class="message-body">

                    <span class="message-sender">
                        System
                    </span>

                    <div class="message-bubble">

                        Error connecting to AI.

                    </div>

                </div>

            </div>
        `;

        console.error(error);

    }

}