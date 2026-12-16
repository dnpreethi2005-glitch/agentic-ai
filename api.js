const API_BASE_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

async function request(path, options = {}) {
  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...options.headers,
      },
    });
  } catch (error) {
    if (error instanceof TypeError) {
      throw new Error(
        "Cannot reach the chatbot backend. Check that FastAPI is running.",
      );
    }
    throw error;
  }

  let data;
  try {
    data = await response.json();
  } catch {
    throw new Error("The backend returned an invalid response.");
  }

  if (!response.ok) {
    const detail = typeof data.detail === "string" ? data.detail : null;
    throw new Error(detail || `Backend request failed (${response.status}).`);
  }

  return data;
}

export function getModels() {
  return request("/models");
}

export function sendChat({ message, sessionId, provider, model }) {
  return request("/chat", {
    method: "POST",
    body: JSON.stringify({
      message,
      session_id: sessionId,
      provider,
      model,
    }),
  });
}

export function clearConversation(sessionId) {
  return request("/clear", {
    method: "POST",
    body: JSON.stringify({ session_id: sessionId }),
  });
}
