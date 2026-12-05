# 🧠 MemoryMesh — Conflict-Aware Long-Term AI Memory

**SpectoV SNH 2026 | Problem Statement: AI-03**

*Information changes. Your AI should remember why.*

🚀 **[Live Demo](https://memorymesh-intelligence.streamlit.app/)**

## Overview

MemoryMesh is a conflict-aware AI memory system that manages evolving information without silently overwriting historical knowledge. It evaluates incoming evidence using temporal validity, context, confidence and source provenance to determine whether information should be replaced, modified, coexist or be rejected.

Designed for IT operations teams, it helps track changing configurations, operational decisions and their dependencies.

## Key Features

- **Conflict-Aware Reconciliation:** Detects and handles contradictory information.
- **Temporal Reasoning:** Preserves historical knowledge and enables date-specific retrieval.
- **Memory Graph:** Visualizes memory relationships and dependencies.
- **Provenance Tracking:** Maintains sources, confidence weights and audit history.
- **Context-Aware Retrieval:** Provides evidence-backed answers using local NLP and relevance ranking.
- **Dependency Impact Analysis:** Identifies potentially affected memories when information changes.
- **Persistent Cloud Memory:** Automatically saves and restores private browser workspaces using Supabase.
- **Backup & Restore:** Supports JSON backups and optional workspace recovery.

## System Architecture

```mermaid
flowchart TD
    A[User] --> B[Streamlit Interface]
    B --> C[NLP and Structured Input]
    C --> D[Memory Reconciliation Engine]
    D --> E[SQLite Memory State]
    E --> F[Memory Graph and Audit]
    E --> G[Evidence-Backed Retrieval]
    E --> H[Dependency Analysis]
    E <--> I[Cloud Persistence]
    I <--> J[Supabase]
    K[Browser Identity] --> I
```

## Demonstration

| Incoming Information | Memory Behaviour |
|---|---|
| Server A uses Python 3.10 | Stores initial memory |
| Server A migrated to Python 3.12 | Updates current knowledge and preserves history |
| Server A uses Python 3.9 in staging | Coexists in a separate context |
| Unverified report claims Python 3.11 in production | Flags contradictory evidence |

The built-in synthetic demo also demonstrates dependency impact, provenance and historical retrieval.

## Technology Stack

- **Frontend:** Streamlit, HTML, JavaScript
- **Backend:** Python
- **Database:** SQLite, Supabase (PostgreSQL)
- **Graph Analysis:** NetworkX
- **Intelligence:** Rule-based NLP, TF-IDF, deterministic reasoning
- **Deployment:** GitHub, Streamlit Community Cloud

No external paid AI API is required during application execution.

## Installation

Python 3.12 is recommended.

```bash
git clone https://github.com/BhoomiSaxena/MemoryMesh-SNH26.git
cd MemoryMesh-SNH26
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

For persistent local SQLite storage on Windows, use `run.bat`.

### Cloud Persistence

MemoryMesh uses Supabase for automatic, persistent memory storage. The live application is preconfigured and requires no additional setup.

For self-hosting, use `supabase_setup.sql` and configure Supabase credentials through Streamlit Secrets. Credentials are excluded from the repository for security.

## Testing & Evaluation

- **37/37 automated tests passed** — reported development results.
- Seven synthetic benchmark scenarios against an append-only baseline.
- Manual verification of cloud persistence, automatic restoration, workspace isolation and deployment.

```bash
python -m unittest discover -v
python benchmark.py
```

## Limitations

MemoryMesh uses rule-based NLP, heuristic confidence weights and lexical retrieval. Sources are user-provided, and dependency relationships represent potential impact rather than proven causality. Browser-based workspace access is not full account authentication.

Evaluation uses synthetic data rather than independent real-world benchmarks. The application is intended for non-sensitive information and hackathon demonstration.

## AI Assistance Disclosure

OpenAI ChatGPT assisted with architecture planning, code generation, debugging, automated tests and documentation. The participant performed integration, configuration, testing and deployment.

---

**MemoryMesh — Remember the past. Understand the present. Reason about change.**