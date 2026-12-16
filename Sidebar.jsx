export default function Sidebar({
  chats,
  activeChatId,
  onSelectChat,
  onNewChat,
}) {
  return (
    <aside className="sidebar">
      <a className="brand" href="/" aria-label="Local AI Chat home">
        <span className="brand-mark">✳</span>
        <span>Local AI</span>
      </a>

      <button className="new-chat-button" onClick={onNewChat} type="button">
        <span aria-hidden="true">＋</span>
        New chat
      </button>

      <div className="sidebar-section-label">RECENTS</div>
      <nav className="chat-list" aria-label="Recent conversations">
        {chats.map((chat) => (
          <button
            className={`chat-list-item ${
              chat.id === activeChatId ? "active" : ""
            }`}
            key={chat.id}
            onClick={() => onSelectChat(chat.id)}
            type="button"
            title={chat.title}
          >
            <span className="chat-list-icon" aria-hidden="true">
              ◷
            </span>
            <span className="chat-list-title">{chat.title}</span>
          </button>
        ))}
      </nav>

      <div className="sidebar-footer">
        <span className="status-dot" />
        <span>Local-first, private by design</span>
      </div>
    </aside>
  );
}
