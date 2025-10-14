import { useState, useEffect, useRef } from "react";

export default function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [isOpen, setIsOpen] = useState(false);
  const [isTyping, setIsTyping] = useState(false);
  const chatEndRef = useRef(null);

  const scrollToBottom = () => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isTyping]);

  const sendMessage = async () => {
    if (!input.trim()) return;
    const newMessage = { sender: "user", text: input };
    setMessages((prev) => [...prev, newMessage]);
    setInput("");
    setIsTyping(true);

    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: input }),
      });
      const data = await res.json();
      setMessages((prev) => [...prev, { sender: "bot", text: data.reply }]);
    } catch {
      setMessages((prev) => [
        ...prev,
        { sender: "bot", text: "❌ Connection error." },
      ]);
    } finally {
      setIsTyping(false);
    }
  };

  return (
    <div>
      {/* Floating chat button */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        style={{
          position: "fixed",
          bottom: "20px",
          right: "20px",
          background: isOpen ? "#dc3545" : "#007bff",
          color: "#fff",
          border: "none",
          borderRadius: "50%",
          width: "60px",
          height: "60px",
          fontSize: "26px",
          cursor: "pointer",
          boxShadow: "0 4px 12px rgba(0,0,0,0.3)",
          transition: "all 0.3s ease",
          transform: isOpen ? "rotate(180deg)" : "rotate(0deg)",
        }}
        title={isOpen ? "Close chat" : "Open chat"}
      >
        {isOpen ? "✖" : "💬"}
      </button>

      {/* Chat window */}
      <div
        style={{
          position: "fixed",
          bottom: "90px",
          right: "20px",
          width: "320px",
          height: isOpen ? "420px" : "0px",
          background: "#fff",
          border: isOpen ? "1px solid #ccc" : "none",
          borderRadius: "12px",
          overflow: "hidden",
          boxShadow: isOpen ? "0 4px 12px rgba(0,0,0,0.2)" : "none",
          display: "flex",
          flexDirection: "column",
          padding: isOpen ? "10px" : "0",
          transform: isOpen ? "scale(1)" : "scale(0.8)",
          opacity: isOpen ? 1 : 0,
          transition: "all 0.3s ease-in-out",
        }}
      >
        {isOpen && (
          <>
            {/* Message container */}
            <div
              style={{
                flex: 1,
                overflowY: "auto",
                marginBottom: "10px",
                padding: "5px",
                scrollBehavior: "smooth",
              }}
            >
              {messages.map((msg, i) => (
                <div
                  key={i}
                  style={{
                    textAlign: msg.sender === "user" ? "right" : "left",
                    margin: "6px 0",
                    opacity: 0,
                    animation: "fadeIn 0.4s ease forwards",
                    animationDelay: `${i * 0.05}s`,
                  }}
                >
                  <span
                    style={{
                      display: "inline-block",
                      background:
                        msg.sender === "user" ? "#007bff" : "#f1f0f0",
                      color: msg.sender === "user" ? "#fff" : "#000",
                      padding: "8px 12px",
                      borderRadius: "15px",
                      maxWidth: "80%",
                      wordWrap: "break-word",
                    }}
                  >
                    {msg.text}
                  </span>
                </div>
              ))}

              {/* Animated typing indicator */}
              {isTyping && (
                <div
                  style={{
                    display: "inline-flex",
                    alignItems: "center",
                    gap: "4px",
                    background: "#f1f0f0",
                    borderRadius: "15px",
                    padding: "6px 10px",
                    marginTop: "4px",
                    marginLeft: "4px",
                    width: "fit-content",
                    animation: "fadeIn 0.3s ease forwards",
                  }}
                >
                  <div className="dot" style={{ animationDelay: "0s" }}></div>
                  <div className="dot" style={{ animationDelay: "0.15s" }}></div>
                  <div className="dot" style={{ animationDelay: "0.3s" }}></div>
                </div>
              )}

              <div ref={chatEndRef}></div>
            </div>

            {/* Input section */}
            <div style={{ display: "flex" }}>
              <input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && sendMessage()}
                placeholder="Type a message..."
                style={{
                  flex: 1,
                  padding: "8px",
                  border: "1px solid #ccc",
                  borderRadius: "8px",
                  outline: "none",
                }}
              />
              <button
                onClick={sendMessage}
                style={{
                  marginLeft: "5px",
                  background: "#007bff",
                  color: "#fff",
                  border: "none",
                  borderRadius: "8px",
                  padding: "8px 12px",
                  cursor: "pointer",
                  transition: "background 0.2s ease",
                }}
              >
                ➤
              </button>
            </div>
          </>
        )}
      </div>

      {/* keyframes */}
      <style>{`
        @keyframes fadeIn {
          from { opacity: 0; transform: translateY(10px); }
          to { opacity: 1; transform: translateY(0); }
        }

        .dot {
          width: 6px;
          height: 6px;
          background-color: #666;
          border-radius: 50%;
          opacity: 0.5;
          animation: bounce 1s infinite;
        }

        @keyframes bounce {
          0%, 80%, 100% { transform: scale(0); opacity: 0.5; }
          40% { transform: scale(1); opacity: 1; }
        }
      `}</style>
    </div>
  );
}
