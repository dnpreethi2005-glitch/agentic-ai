import { useState } from "react";

export default function ChatInput({ disabled, onSend }) {
  const [message, setMessage] = useState("");

  function submitMessage() {
    const cleaned = message.trim();
    if (!cleaned || disabled) return;
    onSend(cleaned);
    setMessage("");
  }

  function handleKeyDown(event) {
    if (event.key === "Enter" && !event.shiftKey && !event.nativeEvent.isComposing) {
      event.preventDefault();
      submitMessage();
    }
  }

  return (
    <form
      className="composer"
      onSubmit={(event) => {
        event.preventDefault();
        submitMessage();
      }}
    >
      <textarea
        aria-label="Message"
        autoComplete="off"
        onChange={(event) => setMessage(event.target.value)}
        onKeyDown={handleKeyDown}
        placeholder="Message the assistant..."
        rows={1}
        value={message}
      />
      <div className="composer-footer">
        <span className="composer-hint">Enter to send · Shift + Enter for a new line</span>
        <button
          aria-label="Send message"
          className="send-button"
          disabled={disabled || !message.trim()}
          type="submit"
        >
          <span aria-hidden="true">↑</span>
        </button>
      </div>
    </form>
  );
}
