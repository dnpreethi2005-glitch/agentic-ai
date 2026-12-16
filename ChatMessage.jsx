export default function ChatMessage({ message }) {
  const isUser = message.role === "user";

  return (
    <article className={`message-row ${isUser ? "user-message" : "ai-message"}`}>
      <div className={`message-avatar ${isUser ? "user-avatar" : "ai-avatar"}`}>
        {isUser ? "Y" : "✳"}
      </div>
      <div className="message-content">
        <div className="message-author">{isUser ? "You" : "Assistant"}</div>
        <p>{message.content}</p>
      </div>
    </article>
  );
}
