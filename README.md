# Homework Helper

A local homework assistant chatbot. Ask it about assignments, due dates or study tips — it answers using your actual homework list, and everything runs on your own machine through [Ollama](https://ollama.com). No cloud, no API keys, no data leaving your laptop.

## Screenshot

![Homework Helper - assignment sidebar and chat UI](docs/screenshots/homework_helper.png)

## Features

- **Chat with a local LLM** — `llama3.1` by default, or pick any model you have installed (the model dropdown lists what Ollama reports)
- **Assignment sidebar** — pending / done counts, per-subject cards with deadlines and overdue badges, loaded from `homework_data.json`
- **Suggested prompts** — "What's due soon?", "Study tip", "Incomplete tasks" to get started quickly
- **Markdown answers** — rendered in the chat with `marked.js`
- **Small REST API** — `POST /api/chat`, `GET /api/homework`, `GET /api/models`, `GET /api/health`
- **Works offline** — once Ollama and the model are installed, nothing touches the internet

## Tech Stack

Python 3.11+, FastAPI, httpx, uvicorn, Ollama (`llama3.1:latest`), vanilla HTML/CSS/JS, marked.js

## Getting Started

1. Install [Ollama](https://ollama.com) and pull a model:

   ```bash
   ollama pull llama3.1
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Start the backend (or double-click `start_backend.bat`):

   ```bash
   python backend.py
   ```

4. Open <http://localhost:5000> (or run `start_frontend.bat`).

Edit `homework_data.json` to replace the sample assignments with your own.

## Project Structure

```
homework_chatbot/
├── backend.py              # FastAPI app: chat, homework, models and health endpoints
├── static/
│   ├── index.html          # Chat UI + assignment sidebar
│   └── neokul_logo.jpg     # Sidebar logo
├── homework_data.json      # Your assignments (edit me)
├── requirements.txt
├── start_backend.bat       # Launch the backend
└── start_frontend.bat      # Open the UI in your browser
```

## Notes

- The sample homework entries (Mathematics, History, Physics) are placeholders — swap in your real assignments.
- CORS is deliberately wide open (`allow_origins=["*"]`) because the app is meant for local use. Tighten it before putting this on a public server.
- The backend forwards your homework list to the local Ollama model as prompt context; nothing is stored or sent anywhere else.

---

**About the author:** I'm Aarav, a 15-year-old developer, and this is one of my self-taught experiments. Found a bug or have an idea? Open an issue — I'd love to hear it.
