const form = document.getElementById("chat-form");
const input = document.getElementById("message");
const messages = document.getElementById("messages");
const welcome = document.getElementById("welcome");
const sendButton = form.querySelector("button[type=submit]");

function addMessage(role, content) {
  welcome.hidden = true;
  const item = document.createElement("div");
  item.className = "message " + role;
  item.textContent = content;
  messages.appendChild(item);
  item.scrollIntoView({ behavior: "smooth", block: "end" });
}

async function loadHistory() {
  try {
    const response = await fetch("/api/history");
    if (!response.ok) return;
    const data = await response.json();
    for (const message of data.messages || []) addMessage(message.role, message.content);
  } catch (_) {}
}

async function sendMessage(text) {
  const value = text.trim();
  if (!value || sendButton.disabled) return;
  addMessage("user", value);
  input.value = "";
  sendButton.disabled = true;
  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: value })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "تعذر إرسال الرسالة");
    addMessage("assistant", data.reply);
  } catch (error) {
    addMessage("assistant", "صار خطأ بالاتصال بالخادم: " + error.message);
  } finally {
    sendButton.disabled = false;
    input.focus();
  }
}

form.addEventListener("submit", event => {
  event.preventDefault();
  sendMessage(input.value);
});
input.addEventListener("keydown", event => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    form.requestSubmit();
  }
});
document.querySelectorAll("[data-prompt]").forEach(button => {
  button.addEventListener("click", () => sendMessage(button.dataset.prompt));
});
document.getElementById("clear").addEventListener("click", async () => {
  if (!confirm("تمسح سجل المحادثة؟")) return;
  try {
    const response = await fetch("/api/reset", { method: "POST" });
    if (!response.ok) throw new Error("تعذر المسح");
    messages.replaceChildren();
    welcome.hidden = false;
  } catch (error) {
    alert(error.message);
  }
});
loadHistory();
