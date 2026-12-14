# Darrshan Govender

Industrial AI engineer in Durban, South Africa, and founder of Agulhas Code: I build predictive maintenance, cited procedure assistants and supervised agents for heavy industry, and I publish how each one was tested and where it fails.

**Start here**

1. [**closed-loop-v3**](https://github.com/darrshangovender/closed-loop-v3) (v0.3): a pre-registered study, run on 14 December 2026. It reproduced all 70 of v0.2's published numbers before it added anything.
2. [**The interactive lab**](https://darrshangovender.github.io/lab/closed-loop/): the effect the series measures, replayed on NASA's simulated engine data.
3. [**maintenance-agent**](https://github.com/darrshangovender/maintenance-agent): drafts a work order, checks it with a 16-rule verifier that has no model in it, and stops at a signed human approval. It blocked 1,195 of 1,201 seeded unsafe drafts, and the six misses are listed.

## Research: does a maintenance model still work once it acts on the plant?

Three studies in a row. The rules for each were fixed before its held-out data was read. A loss and an inconclusive result are published at the same size as a win. Each version reproduces the one before it exactly, then adds one question.

| Study | Question | Registered result |
|---|---|---|
| [**closed-loop**](https://github.com/darrshangovender/closed-loop), v0.1<br>synthetic plant | Does closing the loop move the coverage of remaining-life intervals? | The thesis lost on pooled coverage. It was inconclusive in the trend stratum. |
| [**closed-loop-v2**](https://github.com/darrshangovender/closed-loop-v2), v0.2<br>NASA C-MAPSS, simulated, not field data | Does coverage survive a replacement policy? | V1, calibrated once, kept its lower-bound coverage (-0.0058). V2L, which recalibrates on outcomes, lost 0.0767 of it. |
| [**closed-loop-v3**](https://github.com/darrshangovender/closed-loop-v3), v0.3<br>NASA C-MAPSS, simulated, not field data | Why did V2L lose it: the hidden labels? | By the rule registered before the run, the thesis is not settled: 3 wins, 2 inconclusive, 0 losses.<br>With the true labels the gap stayed inside the band of 0.03 either side of zero (2 wins).<br>The hidden labels cost 0.0749 of coverage (win).<br>By point estimate the repair recovered most of the gap (-0.0154 against -0.0767), and the run does not show that it holds coverage (2 inconclusive). |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/gap-nominal-dark.svg">
  <img src="assets/gap-nominal-light.svg" alt="Dot and interval chart on NASA C-MAPSS, simulated and not field data. Closed-loop minus open-loop lower-bound coverage, nominal condition, pooled over 373 units, intervals at level 0.05, descriptive. V1 -0.0058, V2L -0.0767, V3L -0.0592, VO -0.0017, VR -0.0154, VP -0.0053. A band of plus and minus 0.03 and zero are marked. Only V2L and V3L lie wholly below the band." width="100%">
</picture>

<sub>Closed-loop minus open-loop lower-bound coverage on C-MAPSS, which NASA's engine model simulates. It is not field data. Intervals at level 0.05, descriptive. The chart is generated from v0.3's `results.json` by [`tools/make_gap_chart.py`](tools/make_gap_chart.py).</sub>

## The rest of the work

Each README says what its numbers were measured on and has a limitations section.

### Industrial

- **[asset-health](https://github.com/darrshangovender/asset-health)**: predictive maintenance on a seeded synthetic fleet. At the designed fault size it detects 80 of 80 injected failures, 79 with three or more days' warning. At 0.15 of that size, replacing parts by age is cheaper, and the README says so.
- **[plant-copilot](https://github.com/darrshangovender/plant-copilot)**: answers in Arabic and English only from controlled plant documents, cites clause and revision, and refuses when the documents are silent. 0 leaks in 4,603 access-control probes on a synthetic corpus, for the identity the host supplies.
- **[maintenance-agent](https://github.com/darrshangovender/maintenance-agent)**: see Start here. The README gives a denominator, and what it can and cannot show, beside every result.

<details>
<summary><b>Agents and safety</b></summary>

- **[guardrail](https://github.com/darrshangovender/guardrail)**: prompt-injection detection, checksum-validated PII redaction for Saudi and South African identifiers, and groundedness checks. It flags 59.6% of 193 attacks and 0 of 178 benign prompts on held-out public data, and 15.2% of 552 on a harder second set.
- **[sql-guardrails](https://github.com/darrshangovender/sql-guardrails)**: parses LLM-written SQL with sqlglot and runs only a single read-only statement over allowed tables and functions. Ships an adversarial corpus.
- **[mcp-gateway](https://github.com/darrshangovender/mcp-gateway)**: wraps an MCP server with API-key auth, tenant isolation, per-tool guardrails, rate limits and an audit log. Has a STRIDE threat model.
- **[agent-runtime](https://github.com/darrshangovender/agent-runtime)**: a checkpointed executor for agent graphs. It resumes a crashed run from its last checkpoint, breaks identical-call loops and validates model output against a schema.
- **[agent-tool-router](https://github.com/darrshangovender/agent-tool-router)**: picks one tool or refuses with a typed reason. On its 67 synthetic test cases it refuses 24 of the 27 it should, and wrongly refuses 18 of the 40 it should route. The README reports both.
- **[multi-agent-orchestrator](https://github.com/darrshangovender/multi-agent-orchestrator)**: a small multi-agent loop in plain code, with typed handoffs, a shared workspace and a structured trace. Runs offline on a deterministic mock model.
- **[whatsapp-agent-kit](https://github.com/darrshangovender/whatsapp-agent-kit)**: WhatsApp Business flows with webhook dedup, human handoff, quiet hours, opt-out keywords in English, Afrikaans and isiZulu, and POPIA-aware redaction. Runs against a mock transport.
- **[insightengine](https://github.com/darrshangovender/insightengine)**: English questions over a SQL warehouse. The generated SQL passes a read-only AST guard first, and comes back with the answer. Synthetic demo warehouse.

</details>

<details>
<summary><b>Retrieval and evaluation</b></summary>

- **[rag-eval-harness](https://github.com/darrshangovender/rag-eval-harness)**: scores faithfulness, answer relevance and recall@k for a RAG pipeline and exits non-zero on a regression, so it can gate a merge. The offline judge uses word-overlap proxies.
- **[prompt-eval-toolkit](https://github.com/darrshangovender/prompt-eval-toolkit)**: compares two prompt versions on one dataset with a paired-bootstrap p-value and interval and a sign test, checked against known answers and scipy.
- **[prompt-versioner](https://github.com/darrshangovender/prompt-versioner)**: prompts versioned in one SQLite file, with diff, one-command rollback and hash-stable weighted A/B routing.
- **[rag-graph](https://github.com/darrshangovender/rag-graph)**: vector retrieval plus a bounded multi-hop walk over an extracted graph. On 80 synthetic multi-hop questions, full support at k=5 rises from 25% to 57%. One-hop questions score 100% either way.
- **[rag-chatbot](https://github.com/darrshangovender/rag-chatbot)**: support Q&A over a synthetic knowledge base with hybrid dense and BM25 retrieval. A post-processor deletes any sentence without a citation, and a doubtful answer goes to a person.
- **[doc-intelligence](https://github.com/darrshangovender/doc-intelligence)**: PDF and OCR text into schema-validated records, with per-field confidence checked against the source text. Anything under the threshold goes to a human review queue.

</details>

<details>
<summary><b>Cost and inference</b></summary>

- **[cascade](https://github.com/darrshangovender/cascade)**: answers with the cheapest model first and escalates only when a verifier fails. On a simulated model a 2-tier cascade is 5% cheaper at 99% of the strong model's accuracy. The 3-tier one costs more, and the README shows why.
- **[context-compress](https://github.com/darrshangovender/context-compress)**: prompt and RAG context compression with a fact-recall check. On a synthetic RAG set, summarising uses 48% fewer tokens and keeps every fact. Truncation saves 57% and keeps 21.7%.
- **[semantic-cache](https://github.com/darrshangovender/semantic-cache)**: a two-tier LLM response cache, exact hash then embedding similarity. It reports how often it serves a wrong answer next to the hit rate.
- **[llm-cost-tracker](https://github.com/darrshangovender/llm-cost-tracker)**: wraps the OpenAI and Anthropic clients and records tokens, latency and cost per call, tagged by feature, user and tenant, in a SQLite file you own.
- **[thinking-loop](https://github.com/darrshangovender/thinking-loop)**: five published test-time reasoning strategies behind one interface, a critic to pick the winner, and hard token, time and cost budgets. No real-model accuracy has been measured, and the README says so.

</details>

<details>
<summary><b>Applied machine learning</b></summary>

- **[lead-scorer](https://github.com/darrshangovender/lead-scorer)**: ranks inbound leads and is judged on top-decile precision. A logistic-regression control against a calibrated XGBoost scorer, on synthetic leads.
- **[churn-forecasting](https://github.com/darrshangovender/churn-forecasting)**: churn ranking judged on top-decile precision and Brier score, plus Holt-Winters MRR forecasts with horizon-widening intervals. Synthetic data, or the public IBM Telco file.
- **[recommendation-engine](https://github.com/darrshangovender/recommendation-engine)**: popularity, content, ALS and hybrid recommenders on a time-based split, on synthetic data or MovieLens-100K.

</details>

## Contact

Open to contract and fractional work from Durban (UTC+2), one hour behind Riyadh.

[Website](https://darrshangovender.github.io/) · [Agulhas Code](https://agulhascode.co.za) · [LinkedIn](https://www.linkedin.com/in/darrshangovender/)

Follow this profile to see the next registered study when it is published.
