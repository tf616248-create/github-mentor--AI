import { useState } from "react";
import ReactMarkdown from "react-markdown";

type Sender = "You" | "Mentor";

type ChatMessage = {
  sender: Sender;
  content: string;
};

function App() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const sendMessage = async () => {
    const trimmed = input.trim();
    if (!trimmed) {
      return;
    }

    const history = [...messages];
    setMessages((prev) => [...prev, { sender: "You", content: trimmed }]);
    setInput("");
    setLoading(true);

    try {
      const response = await fetch("http://localhost:8000/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ message: trimmed, history }),
      });

      if (!response.ok) {
        throw new Error("Server response was not OK");
      }

      const data = await response.json();
      setMessages((prev) => [
        ...prev,
        { sender: "Mentor", content: data.response ?? "No response returned." },
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          sender: "Mentor",
          content:
            "Unable to reach the backend. Please start the FastAPI server and try again.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (event: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === "Enter" && !event.shiftKey) {
      event.preventDefault();
      sendMessage();
    }
  };

  return (
    <div className="app-shell">
      <header className="app-header">
        <h1>GitHub Mentor</h1>
        <p>Ask the mentor to find beginner-friendly GitHub issues and explore code.</p>
      </header>

      <main className="chat-panel">
        {messages.length === 0 ? (
          <div className="empty-state">Send a message to begin.</div>
        ) : (
          messages.map((message, index) => (
            <div key={index} className={`chat-message ${message.sender.toLowerCase()}`}>
              <div className="sender-label">{message.sender}</div>
              <div className="message-content">
                {message.sender === "Mentor" ? (
                  <ReactMarkdown>{message.content}</ReactMarkdown>
                ) : (
                  <div>{message.content}</div>
                )}
              </div>
            </div>
          ))
        )}
      </main>

      <footer className="chat-input-bar">
        <textarea
          value={input}
          onChange={(event) => setInput(event.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Type your question or repo URL..."
          rows={3}
          disabled={loading}
        />
        <button onClick={sendMessage} disabled={loading || input.trim().length === 0}>
          {loading ? "Sending..." : "Send"}
        </button>
      </footer>
    </div>
  );
}

export default App;
