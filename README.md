# Nexia Health CRM | AI-First HCP Interaction Module

An enterprise-grade prototype for an **AI-First Customer Relationship Management (CRM)** system tailored for pharmaceutical and life science field representatives interacting with Healthcare Professionals (HCPs / Key Opinion Leaders).

Designed specifically around the workflow of a field representative, **Nexia Health CRM** bridges the gap between conversational AI and structured clinical data compliance.

---

## 🌟 Key Features & Dual-Input Architecture

The **Log Interaction Screen** provides two synchronized input methods working in real-time harmony:

1. **Conversational AI Copilot (`Left Panel`)**: Powered by **LangGraph** and `gemma-2-9b-it` (via **OpenRouter / Groq**). Representatives can speak or type natural, unstructured voice notes after a clinical touchpoint.
2. **Structured Interaction Form (`Right Panel`)**: Powered by **React + Redux Toolkit** and **FastAPI** with **MySQL/SQLAlchemy** persistence. As the AI Copilot reasons over the conversation, it dynamically extracts entity fields and **live-synchronizes the right-side form in real time** (`✨ Auto-Synced via AI`), triggering visual highlight rings right before the user's eyes.

---

## 🤖 LangGraph Agent & Mandatory 5 Tools

The core backend intelligence (`app/agent.py`) is governed by a **LangGraph StateGraph (`MessagesState`)** configured with strict system guardrails and `ToolNode` conditional routing (`app/tools.py`). 

The agent is equipped with **exactly five (5) specialized tools** designed for field sales and clinical engagement:

| # | Tool Name | Tool Description & Entity Extraction Logic |
|---|---|---|
| **1** | `log_interaction` | **(Mandatory Tool)** Summarizes unstructured voice notes and extracts structured entity fields (`interaction_type`, `topics_discussed`, `samples_dropped`, `sentiment`, `summary`, `status`). Automatically synchronizes the extracted data into the active draft on the right form without manual entry. |
| **2** | `edit_interaction` | **(Mandatory Tool)** Modifies specific fields of an existing draft log by ID via natural language instructions (e.g., *"Change sentiment to Neutral and add 'Renal Safety' to topics"*). |
| **3** | `search_hcp_history` | Retrieves past clinical touchpoints, previous MSL referrals, and engagement preferences (`preferred_channel`, `tier`) from the MySQL database. |
| **4** | `suggest_next_steps` | Evaluates the clinical topics covered (`efficacy`, `safety`, `dosing`) and HCP sentiment to generate prioritized, tailored recommendations (e.g., *"Send 24-Month Efficacy Reprints"* or *"Connect with MSL for Renal Review"*). |
| **5** | `schedule_followup` | Creates and schedules concrete follow-up tasks with due dates (`assigned_rep`, `action_item`, `due_date`) directly inside the CRM repository. |

### 🛡️ Dynamic On-the-Fly HCP Discovery (`find_or_create_hcp`)
If a representative logs a visit with a new doctor whose name is not yet in the seeded database (e.g., *"Just met with Dr. Jyoti regarding COLIOVEX efficacy..."*), our repository engine dynamically discovers and registers a **new permanent HCP profile** (`HCP-C...`) on the fly instead of falling back to `"Unknown HCP"`.

---

## 🛠️ Technology Stack

- **Frontend**: React 18 with Redux Toolkit (`interactionSlice.js`) and Vite proxying.
- **Backend**: Python 3.11 with FastAPI, Pydantic v2, and Uvicorn.
- **AI / Agent Engine**: LangGraph (`StateGraph`, `ToolNode`, `tools_condition`) + LangChain (`langchain-openai` / `langchain-groq`).
- **LLM Models**: Supported via dual-provider configuration (`LLM_PROVIDER=openrouter` or `LLM_PROVIDER=groq`) using `gemma-2-9b-it:free`.
- **Database**: MySQL 8.0 (via Docker Compose / SQLAlchemy ORM) with local SQLite zero-config fallback.
- **Styling & Typography**: Google Inter Font (`index.html`), custom CSS dark glassmorphism, pulse animations (`@keyframes pulseGlow`), and Lucide React icons.

---

## 🚀 Step-by-Step Setup & How to Run

### Option 1: One-Click Docker Compose (Recommended)
You can run the entire multi-container stack (`MySQL 8.0` + `FastAPI Backend` + `React Frontend`) with a single command:

1. Clone the repository and navigate to the root folder:
   ```bash
   git clone <repo-url>
   cd HCP_MODULE
   ```
2. Copy the example template `.env.example` to `.env` and add your free OpenRouter or Groq API key:
   ```ini
   LLM_PROVIDER=openrouter
   OPENROUTER_API_KEY=sk-or-v1-your_free_api_key_here
   OPENROUTER_MODEL=google/gemma-2-9b-it:free
   ```
   *(Note: You can get a free key at [https://openrouter.ai](https://openrouter.ai) or [https://console.groq.com](https://console.groq.com)).*
3. Launch the containers:
   ```bash
   docker compose up -d --build
   ```
4. Access the live application at **`http://localhost:5173`** (API docs available at `http://localhost:8000/docs`).

---

### Option 2: Local Manual Setup (Without Docker)

#### **1. Backend Setup (`/backend`)**
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env   # Insert your OPENROUTER_API_KEY or GROQ_API_KEY
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

#### **2. Frontend Setup (`/frontend`)**
Open a second terminal window:
```bash
cd frontend
npm install
npm run dev
```
Open your browser to **`http://localhost:5173`**.

---

## 📁 Repository Directory Structure

```text
HCP_MODULE/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── agent.py       # LangGraph StateGraph, ToolNode executor & Form Sync engine
│   │   ├── database.py    # SQLAlchemy ORM engine (MySQL + SQLite fallback)
│   │   ├── main.py        # FastAPI server & interaction log endpoints
│   │   ├── models.py      # Pydantic schemas (ChatRequest, FormState, InteractionLog)
│   │   ├── repository.py  # SQLRepository with auto-seeding & find_or_create_hcp
│   │   └── tools.py       # The 5 mandatory @tool definitions
│   ├── .env.example       # Backend environment variables template
│   ├── Dockerfile         # Backend container configuration
│   └── requirements.txt   # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ChatAssistant.jsx   # Left Panel: AI Copilot chat feed & Action Templates
│   │   │   ├── HcpProfileCard.jsx  # KOL header profile with specialty badges
│   │   │   ├── Header.jsx          # Top bar with Target HCP dropdown & status indicator
│   │   │   └── StructuredForm.jsx  # Right Panel: Live-syncing structured form with pulse animations
│   │   ├── store/
│   │   │   ├── interactionSlice.js # Redux Toolkit state slice & async thunks
│   │   │   └── store.js            # Redux store configuration
│   │   ├── App.jsx                 # Split-screen workspace container
│   │   ├── index.css               # Design system, glassmorphism UI & micro-animations
│   │   └── main.jsx                # React DOM render root
│   ├── index.html                  # HTML entry point with Google Inter font CDN
│   ├── package.json                # Node frontend dependencies & scripts
│   ├── vite.config.js              # Vite server configuration & API proxy
│   └── Dockerfile                  # Frontend container configuration
├── docker-compose.yml              # Multi-container orchestration (MySQL + Backend + Frontend)
├── .gitignore                      # Security rules preventing secret key leaks
├── .env.example                    # Root environment variables template
├── README.md                       # Comprehensive project documentation
├── start.bat                       # Windows one-click local launcher script
└── start.sh                        # Linux/macOS one-click local launcher script
```

---

## 🔒 Security & Key Protection
This repository strictly adheres to secure coding practices. All `.env` and `.env.local` files are excluded via `.gitignore`. Users must supply their own API keys via local environment variables or Docker configuration upon deployment. Zero secret keys are exposed or hardcoded within this repository.
