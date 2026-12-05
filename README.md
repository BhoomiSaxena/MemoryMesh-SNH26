# MemoryMesh — SNH-AI-03
Initial prototype generated with ChatGPT during the build phase. Structured evidence input, rule-based reconciliation, temporal retrieval, source tracking, dependency review, graph and audit snapshots. Synthetic demo authored for this project. Dependencies: Python, Streamlit, NetworkX, SQLite. No external model yet. Confidence is user supplied, not calibrated. Session storage is temporary; export exists but restore and durable hosted storage are pending. Semantic NLP, robust interval handling, conflict resolution review workflow, benchmark and deployment verification remain pending. Do not present this prototype as complete.

Run: `python -m pip install -r requirements.txt` then `python -m streamlit run app.py`. Test: `python -m unittest -v`.

## Phase 2
Local pattern-based NLP extracts supported sentences into a reviewable draft. Missing source/context are not invented; dates default to today and require confirmation. Evidence category and date support produce transparent heuristic weights, not calibrated probabilities. Query expansion uses a small synonym dictionary, not embeddings. No external AI API is used yet. ChatGPT assisted code generation. Session storage and advanced temporal/dependency handling remain prototype limitations.

Phase 3 adds a read-only dependency impact lab with shortest dependency paths, date-filtered contradictory evidence pairs and evidence history. The synthetic demo now includes a two-hop dependency chain. Historical conflict pairs use current recorded validity intervals; use Audit & replay for transaction-time snapshots. Dependency links are user supplied; impact is potential, not proven causality. AI assistance: ChatGPT generated source and tests; participant must review and disclose use.

## Phase 4
Dashboard styling and a date-filtered graph explorer with entity selection and evidence inspection. Graph dates classify validity intervals but do not reconstruct past conflict/review flags; use audit replay for recorded snapshots. Graph edges are user-declared dependencies.

## Phase 5 evaluation
Run `python benchmark.py` or use the Evaluation tab. Seven synthetic scenarios compare against a deliberately simple append-only baseline with context filtering. These are developer-authored capability checks, not independent accuracy benchmarks. Engine timings cover insertion only. NLP is tested separately by unit tests. No claim of superiority over advanced memory systems is made.

## Phase 6 storage and retrieval
Double-click run.bat for opt-in persistent local SQLite storage, or set `$env:MEMORYMESH_LOCAL='1'` in PowerShell before launching. Hosted mode defaults to isolated temporary session databases; do not enable local mode on a public shared server. Download and restore portable JSON backups in an empty workspace. Backups are user-provided, not authenticated evidence; use trusted synthetic data only. JSON restore validates fields and uses parameterized SQL. No cloud database or authentication yet. Character n-gram TF-IDF ranking adds typo tolerance, not neural semantic understanding. AI-assisted development with ChatGPT must be disclosed. No real-world accuracy claim.

Phase 6A: simplified navigation, onboarding, evidence cards and reconciliation explanations. Retrieval remains ranked evidence, not generative QA. Existing engine and storage unchanged.

## Phase 6B
Extractive question answering uses explicit entity matching, attribute synonyms and date/context filtering. It is rule-based NLP, not a pretrained model. Disputed claims are grouped by value; weights are not probabilities. Select dates manually. AI-assisted development must be disclosed.

Phase 6C: matching disputed claims merge prospectively; existing duplicates remain for audit. Graph next-claim edges indicate adjacent intervals, not verified replacement events. AI-assisted implementation; review and disclose before submission.

## Final development update (6D/6E)
Hosted mode uses a separate in-memory SQLite connection per Streamlit session, retained across reruns but not server restarts or lost sessions. No durable cloud database, authentication or encryption is provided. Use synthetic/non-sensitive evidence only. Export JSON and restore in an empty session for portable persistence. Local mode retains memory.db; never enable it on shared hosting. SQLite export uses Python 3.11+ serialize(). Deploy with Python 3.11 or 3.12, app.py as entry point, requirements.txt and default hosted mode. Verify in two independent browser sessions. Do not commit databases, backups or secrets.

## Submission compliance checklist
- AI-03: graph (graph_view.py), contradiction and reconciliation (engine.py), temporal retrieval (engine.py, answers.py), provenance (source fields and audit snapshots), context retrieval (answers.py, semantic.py), conflicting synthetic demonstration (app.py).
- Target users: IT operations teams; example data is synthetic. Rule-based NLP and heuristic weights, not a trained model or calibrated probabilities. Historical status flags can reflect later updates; audit replay shows recorded snapshots. No independent accuracy benchmark. Source strings are user supplied, not verified identities. Existing duplicates remain. No production security or scalability claim.
- Significant tools: ChatGPT assisted generation of source, tests and documentation; Python, SQLite, Streamlit, NetworkX. Review installed dependency licenses before submission; retain applicable notices. Participant must understand and verify implementation, confirm build dates, and disclose actual tools used. Do not claim unaided authorship.
- Before submission: verify payment, registration ID, repository and live demo access, video, architecture, documentation, actual evaluation results and deadline. Do not include personal or confidential evidence.

## Phase 6H
Extended local rule-based extraction for scheduling, relocation, prices, preferences, deadlines and status, with attribute hints for questions. Confirm effective date separately from scheduled date, and supply missing source and context. Unsupported patterns still require structured entry; no unrestricted language understanding.
