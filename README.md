# Local AI Chatbot

A local-first chat application with a FastAPI backend, Ollama models, an optional
OpenRouter cloud provider, and a React/Vite web interface.

## What is implemented

- Interactive Python terminal chatbot with conversation context.
- FastAPI endpoints for health, model listing, chat, and clearing history.
- Session IDs keep different browser conversations separate.
- Ollama local inference and optional OpenRouter inference.
- React chat UI with conversation list, model selection, loading feedback, and
  responsive layout.
- OpenRouter credentials stay in the backend `.env` file.

Conversation history is held in backend memory and is cleared when the backend
process restarts. Do not run multiple backend workers unless session storage is
moved to a shared store.

## Requirements

- Python 3.10 or later (tested here with Python 3.14).
- Ollama for local inference.
- Node.js LTS and npm for the frontend.
- Git for source control (optional).
- An OpenRouter account and API key only if you want to use cloud inference.

To install Node.js without the MSI installer, install Fast Node Manager (FNM):

```powershell
winget install Schniz.fnm
```

Open a new PowerShell terminal, then activate FNM and install Node.js LTS:

```powershell
fnm env --use-on-cd --shell powershell | Out-String | Invoke-Expression
fnm install --lts
fnm use lts-latest
node --version
npm.cmd --version
```

If `fnm` is not found after opening a new terminal, restart VS Code so it
refreshes its `PATH`.

## Ollama setup

Check Ollama and its installed models:

```powershell
ollama --version
ollama list
```

The current installation has `llama3.2:latest`. To use the requested Qwen model:

```powershell
ollama pull qwen2.5:3b
ollama list
```

Keep Ollama running while using a local model. The API defaults to
`llama3.2:latest` so the application works with the model already installed.
Set `OLLAMA_MODEL=qwen2.5:3b` in `backend\.env` after the Qwen download completes.

## Python environment and backend

From the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload
```

The API is available at `http://127.0.0.1:8000`. Interactive endpoint
documentation is at `http://127.0.0.1:8000/docs`.

The terminal chatbot is also available:

```powershell
.\.venv\Scripts\python.exe backend\terminal_chatbot.py
```

## OpenRouter configuration

Copy the example file, then replace its placeholder with your own key:

```powershell
Copy-Item backend\.env.example backend\.env
notepad backend\.env
```

Set `OPENROUTER_API_KEY` and, if desired, change `OPENROUTER_MODEL`. Never put
the key in frontend code, commit it, or share it in screenshots. The root and
backend `.gitignore` files exclude `.env`; `.env.example` contains placeholders
only. Restart FastAPI after changing environment settings.

Without a key, the local model still works. Selecting OpenRouter returns a clear
configuration error until the key is set.

## React frontend

Install dependencies and run Vite from a second PowerShell terminal:

```powershell
Set-Location frontend
npm.cmd install
npm.cmd run dev
```

Open the URL Vite prints (normally `http://localhost:5173`). The frontend sends
requests to `http://127.0.0.1:8000` by default. To change it, copy
`frontend\.env.example` to `frontend\.env.local`, set `VITE_API_URL`, then
restart Vite. Never put provider API keys in frontend environment variables.

## API overview

- `GET /` — confirms the backend is responding.
- `GET /models` — lists Ollama models and reports cloud configuration.
- `POST /chat` — JSON fields: `message`, optional `session_id`, `provider`
  (`ollama` or `openrouter`), and optional `model`. The response contains the
  generated text and session ID.
- `POST /clear` — JSON field: `session_id`; clears that conversation.

For a first chat request, omit `session_id`; the backend returns a new one.
Send that ID with later messages to preserve context. The React app creates and
reuses an ID per conversation.

## How a request travels

1. React sends the message, provider, model, and session ID to FastAPI.
2. FastAPI validates the JSON with Pydantic and loads that session's history.
3. The Ollama service calls the local Ollama server, or the OpenRouter service
   sends the request to its OpenAI-compatible API.
4. FastAPI adds the model response to the session history and returns JSON.
5. React renders the actual provider response.

Local inference keeps the prompt on this computer when using Ollama. Cloud
inference sends the prompt to OpenRouter and its selected provider; use it only
for information you are comfortable sending to that service.

## Test the app

With Ollama, FastAPI, and (for browser tests) Vite running:

- Visit `/docs` and check `GET /` and `GET /models`.
- Send multiple messages with the same session ID and check context retention.
- Send a message with a new session ID to check conversations stay separate.
- Try an empty message (FastAPI should return HTTP 422).
- Clear a session with `POST /clear`.
- Try an uninstalled local model (the API should return HTTP 404).
- Stop Ollama and check the API reports an upstream connection error.
- Set a valid OpenRouter key to test cloud inference. An invalid key is reported
  as HTTP 401; no cloud call can succeed until a valid key is configured.

Do not treat the OpenRouter path as verified until you have tested it with your
own key. Never paste the key into chat or commit it.

## GitHub

Install Git for Windows if `git --version` is unavailable. Create an empty
repository on GitHub, then run these commands from the project root:

```powershell
git init
git add .
git status
git commit -m "Build local AI chatbot"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Before committing, confirm `backend\.env` is not listed by `git status`. If a
key is ever committed, revoke it at OpenRouter immediately and create a new key.

## Project layout

```text
backend/
  core/          Environment-backed configuration
  routes/        FastAPI endpoints and session history
  schemas/       Validated request/response models
  services/      Ollama and OpenRouter clients
  main.py        FastAPI app and CORS setup
  terminal_chatbot.py
frontend/
  src/components/ Chat window, messages, input, and sidebar
  src/services/   FastAPI fetch client
  src/App.jsx     Frontend state and provider selection
```
