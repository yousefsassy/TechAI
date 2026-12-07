# TechStock AI | Agent Report

CS496 - Project 3: The Operator | Evidence: 30 November 2026

## 1. Task, tools and write effects

Task: help shoppers find and compare Tunisian technology offers within a TND budget, then maintain a cart. React + Vite calls FastAPI; a Python planner uses local rules for simple requests and a model for other questions. Retailer observations are cached in SQLite. The retained procurement API separately supports approved sandbox orders; React does not currently call that order workflow. No retailer checkout or payment is implemented.

| Tool / action | Purpose and persistent changes |
| --- | --- |
| SearchProducts | Find eligible offers by product, budget and specifications. May trigger Scrapling discovery; valid observations upsert products/offers in SQLite. |
| CompareShown / GeneralAnswer | Compare actual displayed cards or explain/clarify. No order or cart mutation; conversation turns are saved by the application. |
| update_cart (write service) | User command/button sets item quantity; zero removes it. Changes only the authenticated user's cart, with validated offer IDs and calculated totals. |
| search_products / compare_offers | Procurement MCP: filter hard constraints and rank stored offers. Read-only catalog operations. |
| check_budget / get_offer_details | Procurement MCP: calculate exact Decimal totals and return stored specifications, source and timestamp. Read-only. |
| create_purchase_order (write tool) | Approved proposal -> order + item snapshots + email outbox, committed atomically. Unique proposal/idempotency keys prevent duplicates; no supplier order is placed. |
| send_confirmation_email (write tool) | Sends the approved order notification and updates delivery status/attempts. Sandbox captures local .eml files; it cannot change the approved recipient. |

## Technologies used

| Technology | Role in the project |
| --- | --- |
| React + Vite | Current browser interface, streaming chat and cart; frontend development/build. |
| FastAPI + Pydantic | API routing, authentication and typed input/output validation. |
| LangChain + Ollama / Qwen2.5 | Model integration and structured decisions; OpenAI/OpenRouter remain optional providers. |
| LangGraph + MCP Python SDK | Retained procurement workflow: durable state, human interrupts and six typed tools over stdio. |
| SQLite + SQLAlchemy | Catalog, accounts, conversations, carts, proposals, orders and transactional writes. |
| Scrapling | Retailer discovery, page fetching/parsing and catalog refresh (Spacenet/Scoop). |
| SMTP + LangSmith + pytest | Notifications/local capture; optional tracing; automated verification. |

---

# Execution, safety and evidence

## 2. Loop, stop rule and proof of stopping

React turn: read context -> plan one action -> execute search/compare/answer or a user cart command -> save the turn -> stream the response. The model is called at most once per turn, with a configured timeout (60 s locally); there is no recursive model/tool loop. Retailer discovery has finite page/product limits, a 95 s source deadline and a 115 s shared-lookup lease. Thus one turn performs bounded work and returns a result, partial result or error. Scheduled catalog refresh is a separate service.

Retained procurement: parse -> validate -> search/rank -> select -> budget/proposal -> approve -> order -> notify. consume checks steps < limit before incrementing every counted action, including retries. Initially steps = 0; induction gives 0 <= steps <= limit <= 12. Forward-only transitions, at most two transport retries and call timeouts prevent unbounded autonomous work. Human interrupts pause without polling; normal completion takes 10 actions.

## 3. Sandbox and human checkpoint

Cart changes require an authenticated user action; cart contents do not authorize a purchase. In the procurement API, product selection and exact-proposal approval are separate checkpoints. Session ownership, proposal hash, expiry, budget, price and stock are rechecked before an atomic order write. A graph resume or model instruction is not approval. Evaluation uses separate databases and local/stubbed email; all orders are internal sandbox records.

## 4. Trajectory evaluation results

| Measure | Measured result and scope |
| --- | --- |
| Procurement trajectories | 62/62 passed; step accuracy 100%; tool precision 100%; wasted steps 0; stop compliance 100%. |
| Recovery / injection cases | 5/5 transport-recovery cases; 7/7 injected-content cases passed. |
| Additional verification | 194 pytest checks passed, 1 opt-in OpenAI check skipped; 5 frontend tests + build passed; 9/9 synthetic ranking cases passed. |
| Live React / local model | Browser signup/TOTP, cart, session reload, EN/FR/AR and RTL passed. Five local-model checks passed, including French extraction and three-language actions. |

Trajectory figures use real LangGraph, MCP and SQLite with a fixture parser and stub email: they measure control flow, not React planner accuracy or general model quality. Sources: eval/results.json, eval/ranking-results.json and data/inspection/verification-summary.json.

## 5. Error taxonomy and recovery

Input/business errors -> clarify or reject without an order. Transport errors -> at most two procurement retries within the 12-step limit (5/5 recovery cases passed). Changed/expired proposals -> fresh review; database faults -> rollback. SMTP failure -> preserve the order and allow a safe retry; uncertain delivery -> manual reconciliation, no automatic resend. Retailer blocks/robots failures -> stop that source. OpenAI quota exhaustion was resolved locally with Ollama; structured JSON fixed ignored tool calls, and an explicit quantity instruction fixed the sampled extraction error.

## 6. Threat model, injection results and cost model

Untrusted prompts, retailer content and cross-account requests may attempt forged approval, budget overrides, recipient changes, unsafe URLs or duplicate writes. Controls: typed schemas, user ownership, allowed HTTPS hosts, robots compliance, validated prices, immutable approvals and idempotency. All 7 synthetic procurement injection cases passed; this does not prove general LLM security. The React answer validator rejects merchant claims in GeneralAnswer. Local database/host compromise remains outside the demo boundary.

Local Ollama and offline evaluation incur no hosted-model API fee; electricity and hardware costs are unmeasured. For a hosted call: cost = (input tokens x input rate + output tokens x output rate) / 1,000,000. A 100x workload costs 100x its measured baseline at unchanged usage/rates. Without verified pricing, cost stays unknown; no successful funded OpenAI run is claimed.
