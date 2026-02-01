# A2A Agent with Streamlit UI

A fully functional Agent-to-Agent (A2A) communication implementation featuring a **JSON-RPC Server**, a **Python Client**, and a **Streamlit Web Interface**.

## 🌟 Features

-   **Agent Server**: Hosted on `localhost:9999`, implements the A2A protocol.
-   **Streamlit UI**: A modern, responsive chat interface with:
    -   Real-time Online/Offline status.
    -   Dynamic Agent Card visualization (Skills, Capabilities).
    -   Chat history and visual polish.
-   **A2A Client**: A reference CLI client implementation using `ClientFactory`.
-   **Robustness**: Error handling, capabilities negotiation, and context tracking.

## 🛠️ Prerequisites

-   Python 3.12+
-   [uv](https://github.com/astral-sh/uv) (Recommended for dependency management)

## 📦 Installation

Clone the repository and install dependencies using `uv`:

```bash
uv sync
```

## 🚀 Usage

To run the full application, you will need **two terminal windows**.

### 1. Start the Agent Server
This runs the backend agent logic.

```bash
uv run python dummy-Agent/__main__.py
```
*Expected Output:* `INFO: Uvicorn running on http://0.0.0.0:9999`

### 2. Start the Streamlit UI
This runs the frontend web interface.

```bash
uv run streamlit run dummy-Agent/streamlit_app.py
```
*The app will automatically open in your browser at `http://localhost:8501`.*

### (Optional) Run CLI Client
To verify connectivity from the command line:

```bash
uv run python dummy-Agent/client.py
```

## 📂 Project Structure

-   `dummy-Agent/`
    -   `__main__.py`: Server entry point.
    -   `agent_executor.py`: Core agent logic.
    -   `streamlit_app.py`: Streamlit frontend code.
    -   `client.py`: CLI reference client.
-   `pyproject.toml`: Dependency definitions.

## 🤝 Protocol

The agent uses **JSON-RPC 2.0** over HTTP. It exposes:
-   `GET /.well-known/agent-card.json`: Agent Metadata.
-   `POST /`: Message endpoint.
