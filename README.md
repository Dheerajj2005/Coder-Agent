# 🤖 Coder Agent

> **Turn a natural language prompt into a fully working project — automatically.**

Coder Agent is an **AI-powered project generator** built on **LangGraph** + **LangChain**. It orchestrates a pipeline of specialized AI agents — each with a distinct role — that collaborate to plan, build, test, and review code from a single user prompt.

---

## 🧠 How It Works — Agent Pipeline
```mermaid
flowchart LR
  planner([Planner]) --> architect([Architect])
  architect --> coder([Coder])
  coder -->|more work| coder
  coder -->|done| tester([Tester])
  tester -->|failed| coder
  tester -->|passed| review([Review])
  review --> stop([END])
```

Each node is an **independent AI agent** that takes a shared state, does its job, and passes it forward.

| Agent | Role |
|---|---|
| 🗂 **Planner** | Converts the raw prompt into a structured plan |
| 🏗 **Architect** | Breaks the plan into concrete implementation tasks |
| 💻 **Coder** | Writes/updates source files using `write_file` and `read_file` tools |
| 🧪 **Tester** | Runs tests or build commands and interprets results |
| 🔍 **Review** | Audits the final project, adds docs, suggests improvements |

---

## ✨ What It Does

- Accepts a **plain English prompt** like `"Build a calculator web app"`
- Produces a **structured plan** → breaks it into **tasks** → **writes actual files**
- Runs **tests automatically** and loops back to fix failures
- Generates **documentation** and a final review

---

## 📁 Project Structure
```
Coder-Agent/
│
├── main.py                  # CLI entry point
├── agent/
│   ├── graph.py             # State graph — connects all agents
│   ├── prompts.py           # Prompt templates for each agent stage
│   ├── states.py            # Pydantic models for structured state
│   └── tools.py             # File I/O and test-runner tools
│
└── generated_project/       # All generated output lands here
```

---

## ▶️ Getting Started

> **Requirements:** Python 3.11+, virtual environment at `.venv/`

**Run via CLI:**
```powershell
& ".venv/Scripts/python.exe" main.py
```

**Run as a module (preferred):**
```powershell
& ".venv/Scripts/python.exe" -m agent.graph
```

**Example prompt to try:**
```
Build a single-page calculator web app (HTML/CSS/JS) that supports
basic arithmetic, keyboard input, and has unit tests that run via Node.
```

---

## 🔧 Tools Available to the Agent

Defined in `agent/tools.py` and used by the Coder agent:

| Tool | What it does |
|---|---|
| `write_file(path, content)` | Writes a file into `generated_project/` |
| `read_file(path)` | Reads a file from `generated_project/` |
| `list_files(dir)` | Lists all files under `generated_project/` |
| `run_tests(language)` | Runs `pytest` for Python or `npm test` for JS |

> For JavaScript projects, make sure `node` is installed and available in your PATH.

---

## 📌 How to Extend

| Goal | How |
|---|---|
| Add a new agent | Create a function → `graph.add_node(...)` in `agent/graph.py` |
| Change the flow | Edit edges in `agent/graph.py` (e.g., add a `lint` node) |
| Add new tools | Add functions to `agent/tools.py` → use inside `coder_agent()` |
| Change what gets built | Edit the prompt passed to `planner_prompt()` in `agent/prompts.py` |

---

## 🛠 Tech Stack

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Agent_Orchestration-1C3C3C?style=flat)
![LangChain](https://img.shields.io/badge/LangChain-LLM_Framework-1C3C3C?style=flat)