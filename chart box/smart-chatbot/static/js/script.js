/**
 * SmartBot – Customer Support Assistant
 * Frontend interactivity for navigation, chat messaging, typing indicator,
 * sidebar history synchronization, and clear conversation actions.
 */

document.addEventListener("DOMContentLoaded", () => {
    initPublicNavigation();
    initChatWorkspace();
});

function initPublicNavigation() {
    const navToggle = document.getElementById("nav-toggle");
    const siteNav = document.getElementById("site-nav");
    if (!navToggle || !siteNav) {
        return;
    }

    navToggle.addEventListener("click", () => {
        const isOpen = siteNav.classList.toggle("open");
        navToggle.setAttribute("aria-expanded", String(isOpen));
    });

    siteNav.querySelectorAll("a").forEach((link) => {
        link.addEventListener("click", () => {
            siteNav.classList.remove("open");
            navToggle.setAttribute("aria-expanded", "false");
        });
    });
}

function initChatWorkspace() {
    const chatForm = document.getElementById("chat-form");
    if (!chatForm) {
        return;
    }

    const messageInput = document.getElementById("message-input");
    const sendBtn = document.getElementById("send-btn");
    const chatMessages = document.getElementById("chat-messages");
    const typingIndicator = document.getElementById("typing-indicator");
    const errorBanner = document.getElementById("chat-error");
    const historyList = document.getElementById("history-list");
    const historyCount = document.getElementById("history-count");
    const sidebarClearBtn = document.getElementById("sidebar-clear-btn");
    const headerClearBtn = document.getElementById("header-clear-btn");

    const sidebar = document.getElementById("chat-sidebar");
    const mobileMenuBtn = document.getElementById("mobile-menu-btn");
    const sidebarCloseBtn = document.getElementById("sidebar-close-btn");
    const sidebarBackdrop = document.getElementById("sidebar-backdrop");

    let isSubmitting = false;

    const openSidebar = () => {
        if (sidebar) sidebar.classList.add("open");
        if (sidebarBackdrop) sidebarBackdrop.classList.add("visible");
    };

    const closeSidebar = () => {
        if (sidebar) sidebar.classList.remove("open");
        if (sidebarBackdrop) sidebarBackdrop.classList.remove("visible");
    };

    if (mobileMenuBtn) mobileMenuBtn.addEventListener("click", openSidebar);
    if (sidebarCloseBtn) sidebarCloseBtn.addEventListener("click", closeSidebar);
    if (sidebarBackdrop) sidebarBackdrop.addEventListener("click", closeSidebar);

    const scrollToBottom = () => {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    };

    const showError = (message) => {
        errorBanner.textContent = message;
        errorBanner.classList.remove("hidden");
    };

    const clearError = () => {
        errorBanner.textContent = "";
        errorBanner.classList.add("hidden");
    };

    const setTypingVisible = (visible) => {
        if (visible) {
            typingIndicator.classList.remove("hidden");
            typingIndicator.setAttribute("aria-hidden", "false");
            chatMessages.appendChild(typingIndicator);
            scrollToBottom();
        } else {
            typingIndicator.classList.add("hidden");
            typingIndicator.setAttribute("aria-hidden", "true");
        }
    };

    const createBubbleRow = (role, text, timestamp) => {
        const row = document.createElement("div");
        row.className = `message-row ${role === "user" ? "user-row" : "bot-row"}`;

        if (role === "bot") {
            const avatar = document.createElement("img");
            avatar.src = "/static/images/bot-avatar.svg";
            avatar.alt = "SmartBot";
            avatar.className = "msg-avatar";
            row.appendChild(avatar);
        }

        const content = document.createElement("div");
        content.className = `message-content ${role === "user" ? "user-content" : ""}`;

        const bubble = document.createElement("div");
        bubble.className = `message-bubble ${role === "user" ? "user-bubble" : "bot-bubble"}`;

        const paragraph = document.createElement("p");
        paragraph.textContent = text;
        bubble.appendChild(paragraph);

        const timeLabel = document.createElement("span");
        timeLabel.className = "message-time";
        timeLabel.textContent = timestamp;

        content.appendChild(bubble);
        content.appendChild(timeLabel);
        row.appendChild(content);
        return row;
    };

    const appendHistoryItem = (record) => {
        const emptyState = document.getElementById("history-empty");
        if (emptyState) {
            emptyState.remove();
        }

        const button = document.createElement("button");
        button.type = "button";
        button.className = "history-item";
        button.dataset.historyId = String(record.id);

        const title = document.createElement("span");
        title.className = "history-item-title";
        title.textContent = record.user_message;

        const meta = document.createElement("span");
        meta.className = "history-item-meta";
        meta.textContent = record.timestamp;

        button.appendChild(title);
        button.appendChild(meta);
        historyList.appendChild(button);

        const total = historyList.querySelectorAll(".history-item").length;
        historyCount.textContent = String(total);
    };

    const renderEmptyHistory = () => {
        historyList.innerHTML = "";
        const emptyDiv = document.createElement("div");
        emptyDiv.className = "history-empty";
        emptyDiv.id = "history-empty";
        emptyDiv.textContent = "No saved conversations yet. Send a message to begin.";
        historyList.appendChild(emptyDiv);
        historyCount.textContent = "0";
    };

    const highlightMessagePair = (recordId) => {
        const pair = chatMessages.querySelector(`.message-pair[data-record-id="${recordId}"]`);
        if (!pair) {
            return;
        }
        pair.scrollIntoView({ behavior: "smooth", block: "center" });
        pair.classList.add("highlight");
        setTimeout(() => pair.classList.remove("highlight"), 1200);
        closeSidebar();
    };

    // Delegate clicks on sidebar history items (works for server-rendered and dynamic items)
    historyList.addEventListener("click", (event) => {
        const item = event.target.closest(".history-item");
        if (!item) {
            return;
        }
        highlightMessagePair(item.dataset.historyId);
    });

    const submitMessage = async (rawText) => {
        if (isSubmitting) {
            return;
        }

        const trimmed = rawText.trim();
        if (!trimmed) {
            showError("Please enter a message before sending.");
            messageInput.focus();
            return;
        }

        clearError();
        isSubmitting = true;
        sendBtn.disabled = true;
        messageInput.value = "";

        const pair = document.createElement("div");
        pair.className = "message-pair";
        const nowLabel = "Sending...";
        const userRow = createBubbleRow("user", trimmed, nowLabel);
        pair.appendChild(userRow);
        chatMessages.insertBefore(pair, typingIndicator);

        setTypingVisible(true);

        try {
            const responsePromise = fetch("/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ message: trimmed }),
            });

            // Keep typing indicator visible briefly for smooth conversational feel
            const [response] = await Promise.all([
                responsePromise,
                new Promise((resolve) => setTimeout(resolve, 320)),
            ]);

            const data = await response.json();

            if (!response.ok || data.status !== "success") {
                pair.remove();
                showError(data.error || "Unable to send your message. Please try again.");
                return;
            }

            pair.dataset.recordId = String(data.id);
            const userTime = userRow.querySelector(".message-time");
            if (userTime) {
                userTime.textContent = data.timestamp;
            }

            const botRow = createBubbleRow("bot", data.bot_response, data.timestamp);
            pair.appendChild(botRow);
            appendHistoryItem(data);
        } catch (_error) {
            pair.remove();
            showError("Network error while contacting SmartBot. Please check your connection.");
        } finally {
            setTypingVisible(false);
            isSubmitting = false;
            sendBtn.disabled = false;
            scrollToBottom();
            messageInput.focus();
        }
    };

    chatForm.addEventListener("submit", (event) => {
        event.preventDefault();
        submitMessage(messageInput.value);
    });

    messageInput.addEventListener("input", () => {
        if (!errorBanner.classList.contains("hidden") && messageInput.value.trim()) {
            clearError();
        }
    });

    // Quick prompt chips on the welcome card
    chatMessages.querySelectorAll(".prompt-chip").forEach((chip) => {
        chip.addEventListener("click", () => {
            const prompt = chip.dataset.prompt || chip.textContent;
            submitMessage(prompt);
        });
    });

    const handleClearHistory = async () => {
        clearError();
        try {
            const response = await fetch("/clear-history", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
            });
            const data = await response.json();

            if (!response.ok || data.status !== "success") {
                showError(data.error || "Unable to clear conversation history.");
                return;
            }

            chatMessages.querySelectorAll(".message-pair").forEach((pair) => pair.remove());
            renderEmptyHistory();
            closeSidebar();
            messageInput.focus();
        } catch (_error) {
            showError("Network error while clearing conversation history.");
        }
    };

    if (sidebarClearBtn) {
        sidebarClearBtn.addEventListener("click", handleClearHistory);
    }
    if (headerClearBtn) {
        headerClearBtn.addEventListener("click", handleClearHistory);
    }

    scrollToBottom();
}
