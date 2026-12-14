# ARGUS Sentinel - Newbie Quickstart Guide

A comprehensive, zero-assumption tutorial designed for newcomers, analysts, and junior engineers to install, configure, and operate the ARGUS Sentinel platform locally.

## Table of Contents
1. What is ARGUS Sentinel?
2. System Requirements
3. Step 1: Install Software Prerequisites
4. Step 2: Configure Environment
5. Step 3: Run the Entire System with Docker (Easiest)
6. Step 4: Run Microservices Individually with uv
7. Step 5: How to Use the Regional Command Center
8. Common Troubleshooting and FAQ

---

## 1. What is ARGUS Sentinel?

ARGUS Sentinel is an open-source regional crime intelligence and predictive analytics platform. It processes text reports, police dispatches, and scraped internet news articles to:
- Display current crime rates and severity hotspots across urban regions on an interactive map.
- Forecast future crime rates per region using a Recurrent Neural Network (RNN) time-series model.
- Automatically scrape crime news from RSS feeds or web URLs and extract structured crime data with NLP.
- Keep a human in the loop (HITL) so an operator reviews flagged intelligence records and maintains an audit trail.
- Run autonomous AI investigation reports using locally hosted language models and a NetworkX knowledge graph.

---

## 2. System Requirements

- **Operating System**: Windows 10/11, macOS, or Linux (Ubuntu 20.04+ recommended).
- **Processor**: 4 physical CPU cores or more.
- **Memory (RAM)**: 8 GB minimum (16 GB recommended for running multiple containers).
- **Storage**: At least 5 GB of free disk space.
- **Browser**: Google Chrome, Mozilla Firefox, Microsoft Edge, or Brave.

---

## 3. Step 1: Install Software Prerequisites

You only need three free tools to run everything:

### A. Install Python (Version 3.10 or higher)
1. Visit the official Python download page: `https://www.python.org/downloads/`
2. Download the installer for your OS.
3. During installation on Windows, make sure to check the box: **"Add Python to PATH"**.

### B. Install uv (Ultra-Fast Python Package Manager)
On Windows PowerShell:
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

On Linux or macOS:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Verify that uv is installed by running:
```bash
uv --version
```

### C. Install Docker Desktop (Optional but recommended)
1. Download Docker Desktop from `https://www.docker.com/products/docker-desktop/`
2. Follow the standard installation wizard.
3. Start Docker Desktop and ensure the engine status shows "running".

---

## 4. Step 2: Configure Environment

Open your terminal or PowerShell and navigate to the project root:

```bash
cd argus-sentinel
```

Copy the example configuration to create your active `.env` file:

```bash
# On Windows PowerShell
Copy-Item .env.example .env

# On Linux or macOS
cp .env.example .env
```

---

## 5. Step 3: Run the Entire System with Docker (Easiest Method)

If you have Docker Desktop running, you can start all 6 microservices and message brokers with a single command:

```bash
docker-compose up --build
```

Once running, open your web browser and navigate to:

- **Regional Command Center Dashboard**: `http://localhost:3000`
- **Central API Gateway Swagger UI**: `http://localhost:8000/docs`
- **Crime Prediction & RNN Swagger UI**: `http://localhost:8001/docs`
- **Intelligence & HITL Swagger UI**: `http://localhost:8002/docs`
- **News Scraper & Stream Ingestion Swagger UI**: `http://localhost:8003/docs`
- **Ontology Agent Swagger UI**: `http://localhost:8004/docs`

To stop the system at any time, press `CTRL + C` in your terminal, or run:
```bash
docker-compose down
```

---

## 6. Step 4: Run Microservices Individually with uv

### Terminal 1: Crime Prediction & RNN Service
```bash
cd services/crime-prediction-service
uv venv
uv pip install -r pyproject.toml
python -m uvicorn src.main:app --port 8001 --reload
```

### Terminal 2: Intelligence & HITL Service
```bash
cd services/intelligence-hitl-service
uv venv
uv pip install -r pyproject.toml
python -m uvicorn src.main:app --port 8002 --reload
```

### Terminal 3: News Scraper & Stream Ingestion Service
```bash
cd services/stream-ingestion-service
uv venv
uv pip install -r pyproject.toml
python -m uvicorn src.main:app --port 8003 --reload
```

### Terminal 4: Ontology & Agent Service
```bash
cd services/ontology-agent-service
uv venv
uv pip install -r pyproject.toml
python -m uvicorn src.main:app --port 8004 --reload
```

### Terminal 5: Central Gateway API
```bash
cd services/gateway-api
uv venv
uv pip install -r pyproject.toml
python -m uvicorn src.main:app --port 8000 --reload
```

### Terminal 6: Tactical Dashboard
```bash
cd services/tactical-dashboard
uv venv
uv pip install -r pyproject.toml
python -m uvicorn src.main:app --port 3000 --reload
```

Now open `http://localhost:3000` in your web browser.

---

## 7. Step 5: How to Use the Regional Command Center

<details>
<summary>Click to Expand User Interface Instructions</summary>

### 1. Regional Crime Map (Multi-Mode)
- **Live Incidents**: View incident markers color-coded by severity tier.
- **Current Crime Rates**: View regional circles sized by current crime rate per 10k and mean severity.
- **RNN Future Forecast**: Switch between `Elman RNN`, `RNN + Hybrid`, and `Moving Avg` models across 7, 14, or 30-day horizons to see projected future crime rates and trend directions.
- Use the **Dispatch Simulator** at the bottom of the sidebar to inject custom incident reports live.

### 2. News & Text Scraper
- Choose from 4 modes: **Auto RSS News Scraper**, **Target Site URL Scraper**, **Raw Text / Blotter NLP**, or **OSINT Threat Actor Dossiers**.
- Click **[RUN SCRAPER / ANALYZER]** to fetch and parse crime reports, then click **[INGEST TO MAP]** to add an extracted incident directly onto the live map.

### 3. 3D Topology Recon
- Select an entity profile and adjust pitch, yaw, and roll sliders to inspect the 3D spatial risk terrain and network topology.

### 4. HITL Verification Queue
- Review flagged intelligence correlations and click **[AUDIT & VERIFY]** to approve, reject, or escalate with audit notes.

### 5. AI Agent Investigation
- Select a suspect and sector, then click **[EXECUTE AUTONOMOUS INVESTIGATION]** to generate an intelligence report.
</details>

---

## 8. Common Troubleshooting and FAQ

- **Port Conflict (e.g. Port 8000 or 3000 already in use)**:
  Change the port in your `.env` file (e.g. `GATEWAY_PORT=8080`) or stop the application using that port.
- **Docker Build Error**:
  Ensure Docker Desktop is fully started before running `docker-compose up`.
- **Local LLM Connection Timeout**:
  If your local LLM host (`10.210.8.63:8080`) is offline, the agent automatically switches to local deterministic intelligence synthesis so your workflow is never interrupted.
