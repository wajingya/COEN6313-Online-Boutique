# AI Prompt Log

**Course:** COEN6313 — Cloud Programming  
**Project:** Checkout Service Agentification and Canary Migration on GKE  
**Archive date:** December 8, 2026

Related disclosure: [AI Usage Disclosure](./AI_USAGE_DISCLOSURE.md).

## 1. Scope and provenance

This retrospective log was compiled with ChatGPT assistance from accessible historical conversation excerpts and summaries. It is a partial archive, not a complete transcript. Entries labelled summary are paraphrases of retrieved records, not original prompts or verbatim assistant responses. Historical ChatGPT model versions are unverified. Dates below are UTC dates from retrieved records. Original attachments and complete conversation context are not reproduced here. Translated prompts are explicitly labelled and are not verbatim English originals.

## 2. COEN6313 Project: Google Cloud Setup & Online Boutique Deployment

| Date | Retrieved interaction or context (summary) | Recorded AI contribution (summary) |
|---|---|---|
| 2026-09-19 | Course project setup involving a frontend, backend, database and Google Cloud project. | Original assistant response not recovered. |
| 2026-09-20 | CI/CD configuration discussion; original user prompt not recovered. | Described a proposed GitHub Actions, Docker/GHCR and GCP/GKE workflow. This was planning, not evidence that the proposed pipeline was implemented. |
| 2026-11-05 | Vertex AI connectivity and initial model configuration; original user prompt not recovered. | Generated `src/checkoutagent/agent.py` using the Google Gen AI SDK and Gemini 2.5 Flash. Retrieved record describes publisher-model 404 errors and location configuration. |

## 3. Project Progress Review

| Date | Retrieved interaction or context (summary) | Recorded AI contribution (summary) |
|---|---|---|
| 2026-11-29 | Requested a project progress review and incremental guidance; author operates commands while ChatGPT provides guidance. | Reviewed deployment, agentification, MongoDB persistence and evaluation progress; identified monitoring, experiments and reporting as remaining tasks. |
| 2026-12-07 | Report revision; original user prompt not recovered. | Drafted shortened limitations covering persistence without transactional recovery, rollback based on overall error rate, testing-only CI, limited experimental repetitions and estimated shared costs. |
| 2026-12-08 | Documentation review and cleanup; user provided successive README revisions and analysis scripts. | Reviewed execution documentation, including rollback monitoring, cost analysis and visualization. Complete historical responses are not available in this archive. |

## 4. Additional retrieved agentification record

The following record was retrieved from a related project conversation whose exact title could not be verified. It is not attributed to either named conversation above.

**Date:** 2026-10-21

**User prompt (English translation of the retrieved Chinese original; not verbatim):**

> This is the project description. Please take a look at the requirements for the agentification section. [The original ends with an incomplete phrase.]

**Assistant contribution (summary):** Interpreted the agentification requirement, proposed preserving the `PlaceOrder` gRPC API, and recommended Python, Gemini on Vertex AI, native function calling and backend gRPC tools. Suggested cart, product, currency, shipping quote, payment, shipment, cart clearing and confirmation tools. The original project-description attachment and full assistant response are not included in this archive.

A separate retrieved record from the same date describes guidance for generating Python Protobuf modules and records installation of grpcio 1.84.0, grpcio-tools 1.84.0 and google-genai 2.32.0. These are historical installation records, not verified final dependency versions.

## 5. Remaining archival gaps

The retrieved records do not establish complete original prompts and outputs for all implementation, testing, experimental analysis, or report-writing activities. The broader scope of assistance is disclosed in AI_USAGE_DISCLOSURE.md; that disclosure is not a substitute for original prompt records. Exact historical model versions, full context, and artifact-level attribution remain incomplete. Runtime prompts and tool definitions should be inspected in the application source. This log does not establish exact reproducibility or full compliance with the course policy.

Original conversations should be retained and additional verified excerpts added when available. Before sharing any further excerpts, remove credentials, personal information and confidential data, marking redactions explicitly.
