/**
 * AI Hotel Concierge chat UI connected to Google ADK via Django /api/concierge/chat/.
 */
(function () {
  document.addEventListener("DOMContentLoaded", function () {
    const chatForm = document.getElementById("chatForm");
    const chatInput = document.getElementById("chatInput");
    const chatMessages = document.getElementById("chatMessages");
    const typingIndicator = document.getElementById("typingIndicator");
    const chatError = document.getElementById("chatError");
    const sendBtn = document.getElementById("sendChatBtn");
    const clearBtn = document.getElementById("clearChatBtn");

    function scrollToBottom() {
      if (chatMessages) {
        chatMessages.scrollTop = chatMessages.scrollHeight;
      }
    }

    function appendMessage(role, text) {
      const bubble = document.createElement("div");
      bubble.className = "chat-bubble " + (role === "user" ? "bubble-user" : "bubble-assistant");

      const author = document.createElement("div");
      author.className = "bubble-author";
      author.textContent = role === "user" ? "You" : "Concierge";

      const body = document.createElement("div");
      body.className = "bubble-text";
      body.textContent = text;
      body.style.whiteSpace = "pre-wrap";

      bubble.appendChild(author);
      bubble.appendChild(body);
      chatMessages.appendChild(bubble);
      scrollToBottom();
    }

    async function submitMessage(text) {
      const trimmed = text.trim();
      if (!trimmed) return;

      chatError.hidden = true;
      appendMessage("user", trimmed);
      chatInput.value = "";
      typingIndicator.hidden = false;
      sendBtn.disabled = true;

      try {
        const data = await window.HotelConcierge.apiRequest("/api/concierge/chat/", {
          method: "POST",
          body: JSON.stringify({ message: trimmed }),
        });
        appendMessage("assistant", data.reply);
      } catch (err) {
        chatError.hidden = false;
        chatError.textContent = err.message;
      } finally {
        typingIndicator.hidden = true;
        sendBtn.disabled = false;
        chatInput.focus();
      }
    }

    if (chatForm) {
      chatForm.addEventListener("submit", function (event) {
        event.preventDefault();
        submitMessage(chatInput.value);
      });
    }

    document.querySelectorAll(".js-prompt-btn").forEach(function (btn) {
      btn.addEventListener("click", function () {
        submitMessage(btn.dataset.prompt || btn.textContent);
      });
    });

    if (clearBtn) {
      clearBtn.addEventListener("click", async function () {
        try {
          await window.HotelConcierge.apiRequest("/api/concierge/history/", {
            method: "DELETE",
          });
          chatMessages.innerHTML = "";
          appendMessage(
            "assistant",
            "Conversation cleared. How may I assist you with your stay at The Aurelia Grand?"
          );
          chatError.hidden = true;
        } catch (err) {
          chatError.hidden = false;
          chatError.textContent = err.message;
        }
      });
    }

    scrollToBottom();
  });
})();
