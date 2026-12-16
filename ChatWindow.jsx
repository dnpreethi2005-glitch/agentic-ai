import { useEffect, useRef } from "react";
import ChatMessage from "./ChatMessage.jsx";

export default function ChatWindow({ messages, loading, error }) {
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  return (
    <section className="chat-window" aria-live="polite">
      {messages.length === 0 ? (
        <div className="welcome-panel">
          <div className="welcome-mark">✳</div>
          <p className="eyebrow">YOUR AI, YOUR CHOICE</p>
          <h1>What would you like to explore?</h1>
          <p className="welcome-copy">
            Ask a question, brainstorm an idea, or start a conversation.
            Responses come from the model you select above.
          </p>
        </div>
      ) : (
        <div className="message-list">
          {messages.map((message, index) => (
            <ChatMessage key={`${message.role}-${index}`} message={message} />
          ))}
          {loading && (
            <div className="message-row ai-message" role="status">
              <div className="message-avatar ai-avatar">✳</div>
              <div className="message-content">
                <div className="message-author">Assistant</div>
                <div className="typing-indicator" aria-label="Generating response">
                  <span />
                  <span />
                  <span />
                </div>
              </div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>
      )}

      {error && (
        <div className="error-banner" role="alert">
          <span aria-hidden="true">!</span>
          {error}
        </div>
      )}
    </section>
  );
}
