// Holds everything the chat needs: the message list, a loading flag and a send function.
import { useState } from "react";

const API = "http://localhost:8010"; // the backend that one of the seven launcher files started

function describe(error) {
  // fetch throws a TypeError when it cannot reach the server at all, so say what to do about it.
  if (error instanceof TypeError) {
    return `Cannot reach the backend at ${API}. The likely cause is that no launcher file is running. Start one, for example: python backend/01_phoenix.py`;
  }
  return error.message;
}

export function useChat() {
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [sessionId] = useState(() => crypto.randomUUID()); // made once, when this tab opens

  async function sendMessage(text) {
    setMessages((old) => [...old, { role: "user", text }]);
    setLoading(true); // the agent can take several seconds, and silence looks like a bug
    try {
      const response = await fetch(`${API}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: sessionId, message: text }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "The agent could not answer.");
      setMessages((old) => [...old, { role: "agent", text: data.reply }]);
    } catch (error) {
      setMessages((old) => [...old, { role: "error", text: describe(error) }]);
    } finally {
      setLoading(false); // runs whether the call worked or not, so the box never stays stuck
    }
  }

  return { messages, loading, sendMessage, apiUrl: API };
}
