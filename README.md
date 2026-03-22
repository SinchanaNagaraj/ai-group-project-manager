# 🤖 AI Group Project Manager
### Powered by Hindsight Memory + Groq LLM

An AI agent that **remembers** your team's tasks, decisions, and progress — even across sessions.
Built for the Hindsight Hackathon by **Sinchana Nagaraj, Keerthana N, P Sahana**.

---

## 🚀 Quick Start (5 minutes)

### 1. Clone & Install
```bash
git clone https://github.com/YOUR_USERNAME/ai-group-project-manager
cd ai-group-project-manager
pip install -r requirements.txt
```

### 2. Set Up API Keys
```bash
cp .env.example .env
```
Edit `.env` and fill in:
- **HINDSIGHT_API_KEY** → from [Hindsight Cloud](https://ui.hindsight.vectorize.io) (use promo code `MEMHACK315` for $50 free)
- **HINDSIGHT_PIPELINE_ID** → create a pipeline in Hindsight Cloud
- **GROQ_API_KEY** → free from [groq.com](https://groq.com)

### 3. Run
```bash
python main.py
```
Open [http://localhost:8000](http://localhost:8000)

---

## ✨ Features

| Feature | Description |
|---|---|
| 💬 **Chat** | Ask the agent anything about your project |
| 📋 **Assign Tasks** | Assign tasks to team members — stored in Hindsight |
| ⚡ **Log Decisions** | Record team decisions — recalled in future sessions |
| 📊 **Project Status** | Full status report pulled from Hindsight memory |
| 👥 **Team Summary** | Per-member workload breakdown |

---

## 🧠 How Hindsight Memory Works

```
Session 1                          Session 2
─────────                          ─────────
Assign task to Sinchana     →      Agent recalls: "Sinchana owns
Log decision: use React     →      frontend, React was chosen,
                                   API task still pending."
```

Every `retain()` call stores a memory. Every `recall()` call retrieves
relevant memories by semantic similarity — so the agent always has context,
even in a brand new conversation.

### Memory Types Stored
- `task` — task assignments with owner, description, deadline, status
- `decision` — team decisions with who made them
- `chat` — conversation history for continuity

---

## 🏗️ Architecture

```
Browser (Chat UI)
      │
      ▼
FastAPI (main.py)
      │
      ├── agent.py ──► Groq LLM (qwen3-32b)
      │                    ▲
      │                    │ context
      └────────────► Hindsight (retain / recall)
```

---

## 📁 Project Structure

```
ai-group-project-manager/
├── main.py          # FastAPI routes
├── agent.py         # Hindsight + LLM logic
├── templates/
│   └── index.html   # Chat UI
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🔗 Resources
- [Hindsight Docs](https://hindsight.vectorize.io/)
- [Hindsight GitHub](https://github.com/vectorize-io/hindsight)
- [Agent Memory — Vectorize](https://vectorize.io/features/agent-memory)
