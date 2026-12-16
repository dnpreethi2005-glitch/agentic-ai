import { useEffect, useMemo, useState } from "react";
import ChatInput from "./components/ChatInput.jsx";
import ChatWindow from "./components/ChatWindow.jsx";
import Sidebar from "./components/Sidebar.jsx";
import { clearConversation, getModels, sendChat } from "./services/api.js";

function createChat() {
  return {
    id: crypto.randomUUID(),
    title: "New chat",
    messages: [],
  };
}

export default function App() {
  const [chats, setChats] = useState(() => [createChat()]);
  const [activeChatId, setActiveChatId] = useState(() => chats[0].id);
  const [modelInfo, setModelInfo] = useState(null);
  const [selection, setSelection] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const activeChat = useMemo(
    () => chats.find((chat) => chat.id === activeChatId) || chats[0],
    [activeChatId, chats],
  );

  useEffect(() => {
    let active = true;
    getModels()
      .then((data) => {
        if (!active) return;
        setModelInfo(data);
        setSelection(`ollama|${data.selected_model}`);
      })
      .catch((requestError) => {
        if (active) setError(requestError.message);
      });

    return () => {
      active = false;
    };
  }, []);

  const [provider, model] = selection ? selection.split("|", 2) : ["ollama", ""];

  function startNewChat() {
    const chat = createChat();
    setChats((current) => [chat, ...current]);
    setActiveChatId(chat.id);
    setError("");
  }

  async function handleSend(message) {
    if (!activeChat || loading) return;
    const sessionId = activeChat.id;
    const nextMessage = { role: "user", content: message };

    setError("");
    setChats((current) =>
      current.map((chat) =>
        chat.id === sessionId
          ? {
              ...chat,
              title:
                chat.messages.length === 0
                  ? message.slice(0, 36) + (message.length > 36 ? "…" : "")
                  : chat.title,
              messages: [...chat.messages, nextMessage],
            }
          : chat,
      ),
    );
    setLoading(true);

    try {
      const result = await sendChat({
        message,
        sessionId,
        provider,
        model: model || undefined,
      });
      setChats((current) =>
        current.map((chat) =>
          chat.id === sessionId
            ? {
                ...chat,
                messages: [
                  ...chat.messages,
                  { role: "assistant", content: result.response },
                ],
              }
            : chat,
        ),
      );
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleClear() {
    if (!activeChat || activeChat.messages.length === 0 || loading) return;
    setError("");
    try {
      await clearConversation(activeChat.id);
      setChats((current) =>
        current.map((chat) =>
          chat.id === activeChat.id
            ? { ...chat, title: "New chat", messages: [] }
            : chat,
        ),
      );
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  return (
    <div className="app-shell">
      <Sidebar
        activeChatId={activeChat?.id}
        chats={chats}
        onNewChat={startNewChat}
        onSelectChat={(id) => {
          setActiveChatId(id);
          setError("");
        }}
      />

      <main className="main-panel">
        <header className="topbar">
          <div className="mobile-brand">
            <span className="brand-mark">✳</span>
            Local AI
          </div>
          <div className="model-control">
            <label htmlFor="model-select">Model</label>
            <select
              id="model-select"
              onChange={(event) => setSelection(event.target.value)}
              value={selection}
            >
              {(modelInfo?.models || []).map((availableModel) => (
                <option
                  key={availableModel}
                  value={`ollama|${availableModel}`}
                >
                  Local · {availableModel}
                </option>
              ))}
              {modelInfo?.cloud_model && (
                <option
                  disabled={!modelInfo.cloud_configured}
                  value={`openrouter|${modelInfo.cloud_model}`}
                >
                  OpenRouter · {modelInfo.cloud_model}
                  {modelInfo.cloud_configured ? "" : " (API key not set)"}
                </option>
              )}
            </select>
            <span
              className={`provider-indicator ${
                provider === "openrouter" ? "cloud-indicator" : ""
              }`}
              aria-hidden="true"
            />
          </div>
          <button
            className="clear-button"
            disabled={!activeChat?.messages.length || loading}
            onClick={handleClear}
            type="button"
          >
            Clear chat
          </button>
        </header>

        <ChatWindow
          error={error}
          loading={loading}
          messages={activeChat?.messages || []}
        />
        <footer className="composer-area">
          <ChatInput disabled={loading} onSend={handleSend} />
          <p className="disclaimer">
            AI can make mistakes. Verify important information.
          </p>
        </footer>
      </main>
    </div>
  );
}
