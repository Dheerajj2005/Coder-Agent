# Coder Agent

A small *agent-driven* project generator/builder that uses **LangGraph** + **LangChain** style agents to turn a user prompt into a working project. It is structured as a state graph where each node represents a distinct agent role (planner, architect, coder, tester, review).

---

## ✅ What this project does

- Accepts a **natural language prompt** (e.g., "Build a small calculator app")
- Converts it into a **structured plan**
- Breaks the plan into **implementation tasks**
- Implements files automatically using a **tool-enabled coding agent**
- Runs tests/build commands to verify the result
- Reviews and optionally generates documentation

---

## 🧠 Architecture (Graph-Based Agent Pipeline)

This project is built around a **directed state graph** implemented using **LangGraph**.
Each graph node is an agent function that takes a state dictionary and returns a new state dictionary.

### Graph nodes (agents)

- **Planner** — turns the raw user prompt into a structured plan
- **Architect** — breaks the plan into actionable implementation tasks (task plan)
- **Coder** — writes/updates source files using tools like `write_file()` and `read_file()`
- **Tester** — runs tests or build commands and interprets the output
- **Review** — checks the final project, adds docs, and offers improvements

### Graph flow (diagram)

```mermaid
flowchart LR
  planner([Planner]) --> architect([Architect])
  architect --> coder([Coder])
  coder --> |"more work"| coder
  coder --> |"done"| tester([Tester])
  tester --> |"passed"| review([Review])
  tester --> |"failed"| coder
  review --> end([END])
```

### Where the graph lives

- `agent/graph.py` is the main orchestrator and defines the graph structure via `StateGraph`.
- Each node is a function (`planner_agent`, `architect_agent`, `coder_agent`, `tester_agent`, `review_agent`).
- `main.py` drives the graph by invoking `agent.invoke(...)` with a user prompt.

---

## 🧩 Key files and folders

| Path | Purpose |
|------|---------|
| `main.py` | CLI entry point. Prompts the user and runs the graph. |
| `agent/graph.py` | Defines the state graph and connects agents. |
| `agent/prompts.py` | Contains prompt templates for each agent stage. |
| `agent/states.py` | Data models (Pydantic models) used for structured output. |
| `agent/tools.py` | Utility tools for reading/writing files and running commands. |
| `generated_project/` | Output location where generated project files are written. |

---

## ▶️ How to run it

> Requires: Python 3.11+ (setup uses a virtual environment in `.venv/`)

```powershell
# From the repo root:
& ".venv/Scripts/python.exe" main.py
```

Then paste a prompt like:

> Build a small calculator web app (HTML/CSS/JS) with tests and a README.


### Alternative (preferred as a package run)

```powershell
& ".venv/Scripts/python.exe" -m agent.graph
```


## 🧩 How to customize the prompt

The prompt is the *single source of truth* for what this agent will build.
The prompt is consumed by `planner_prompt()` in `agent/prompts.py` and then flows through the graph.

Example prompt (good starting point):

> Build a single-page calculator web app (HTML/CSS/JS) that supports basic arithmetic, keyboard input, and has unit tests that run via Node.


## 🔧 Tooling & Testing

The agent uses tools defined in `agent/tools.py`:

- `write_file(path, content)` — Writes files into `generated_project/`
- `read_file(path)` — Reads files from `generated_project/`
- `list_files(dir)` — Lists files under `generated_project/`
- `run_tests(language)` — Runs `pytest`/`unittest` for Python or `npm test` for JS.

If you want the agent to generate a JavaScript project, ensure `node` is installed and available in your PATH.


## 📌 How to extend or improve the graph

- **Add a new agent node**: Create a new function and add it to `graph.add_node(...)`.
- **Modify the flow**: Change edges in `agent/graph.py` (e.g., add a `lint` node, or redirect failure handling).
- **Add new tools**: Add functions to `agent/tools.py` and use them inside `coder_agent()`.


