// The message list, the input box and the send button.
import { useState } from "react";

import MessageBubble from "./MessageBubble.jsx";

export default function ChatWindow({ messages, loading, onSend }) {
  const [draft, setDraft] = useState(""); // what the user has typed but not sent yet

  function submit(event) {
    event.preventDefault(); // stops the browser from reloading the page
    const text = draft.trim();
    if (!text || loading) return; // ignore empty messages and impatient double clicks
    setDraft("");
    onSend(text);
  }

  return (
    <div className="chat">
      <div className="messages">
        {messages.length === 0 && <p className="hint">Ask about a waiting period, or ask what a policy would cost.</p>}
        {messages.map((message, index) => (
          <MessageBubble key={index} role={message.role} text={message.text} />
        ))}
        {loading && <p className="thinking">PolicyHelper is thinking...</p>}
      </div>
      <form className="composer" onSubmit={submit}>
        <input
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
          placeholder="Type your question"
          disabled={loading}
        />
        <button type="submit" disabled={loading || !draft.trim()}>
          Send
        </button>
      </form>
    </div>
  );
}
