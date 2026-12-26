# Esha Gattineni

**Software engineer: payments, ledgers and AI for finance** · San Francisco, CA · [LinkedIn](https://www.linkedin.com/in/esha-gattineni)

I build backends that move money correctly, even when requests repeat, servers crash or two payments race for the same balance. I also build AI tools for finance teams, with hard limits on what the AI can touch.

**Open to:** backend, payments and applied AI engineering roles in fintech and banking.

## Featured: Card Authorization Engine

**[Live demo](https://card-auth-engine.vercel.app)** (no sign-up) · **[Code](https://github.com/esha-gattineni/card-auth-engine)** · Java 21, Spring Boot, PostgreSQL, React, LangGraph

Approves or declines corporate card payments, holds and settles the money, and reconciles it against the card network's records.

| What fintech teams care about | How it's handled |
| --- | --- |
| **Correct balances** | Double-entry, append-only ledger. Postgres itself rejects unbalanced entries and overdrafts |
| **Duplicate payments** | Every network ID is idempotent. An ID reused for a different payment is refused and raises an alert |
| **Race conditions** | Row locks in one fixed order. Two cards can't both spend the last $100 |
| **Outages** | Approvals made while the engine is down are saved first, then recorded after a restart |
| **Fraud** | Spending limits, card-testing detection, and shadow mode for trying new rules safely |
| **Reconciliation** | Finds missing, duplicate, unmatched and wrong-amount charges in the clearing file |
| **AI with controls** | An agent investigates mismatches with read-only access. Code checks every record and amount it cites, and a person decides |

Backed by 200+ Java tests on a real PostgreSQL database. The card network is simulated. Start with the [design decisions](https://github.com/esha-gattineni/card-auth-engine/blob/main/docs/decisions.md).

## More projects

**[LLM Orchestration Router](https://github.com/esha-gattineni/LLM-orchestration-router)** · Python, FastAPI, LangChain
Sends each request to one of two AI models, falls back if the first one fails, and tracks cost per call. It also turns a plain-English card policy into validated spending limits.

**[Offer Ranking](https://github.com/esha-gattineni/Financial-Offer-Ranking-Engagement-Platform)** · Python, TensorFlow, FastAPI
Predicts which offer someone is most likely to click, trained on 1M rows of public ad-click data. Features only use clicks from the past, so the results aren't inflated by future data.

## Skills

| | |
| --- | --- |
| **Languages** | Java, Python, SQL, TypeScript |
| **Backend** | Spring Boot, FastAPI, REST APIs, PostgreSQL, Flyway |
| **Payments** | Authorization, holds and settlement, double-entry ledgers, idempotency, reconciliation |
| **AI and ML** | LangGraph, LangChain, OpenAI and Claude APIs, TensorFlow, scikit-learn |
| **Testing and delivery** | JUnit, Testcontainers, pytest, k6, Docker, GitHub Actions |
