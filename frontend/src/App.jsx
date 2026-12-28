// Puts the pieces together and shows which backend this page is talking to.
import ChatWindow from "./ChatWindow.jsx";
import { useChat } from "./useChat.js";

export default function App() {
  const { messages, loading, sendMessage, apiUrl } = useChat();

  return (
    <main className="app">
      <header>
        <h1>Policy Helper</h1>
        <p>
          Backend: {apiUrl}. The agent is the same every time. Whichever launcher file you started
          decides which observability tool receives the traces.
        </p>
      </header>
      <ChatWindow messages={messages} loading={loading} onSend={sendMessage} />
    </main>
  );
}
