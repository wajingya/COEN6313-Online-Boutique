# AI Usage Disclosure

## 1. Overview

**Course:** COEN6313 — Cloud Programming

**Project:** From Microservices to AI Agents: Canary Migration and Evaluation of the Checkout Service on Google Kubernetes Engine

**Author:** Jingya Wang

**Supplementary Disclosure Date:** December 8, 2026

This project was conducted with extensive assistance from generative AI throughout the development, deployment, testing, experimental evaluation, and report-writing processes.

This supplementary disclosure provides additional details about the AI assistance acknowledged in Section IV of the submitted Final Project Report. It is prepared with reference to the course document *Guidelines and Policy on AI-Assisted Development* (September 9, 2026).

## 2. AI Tools and Model Versions

| Tool / Model | Provider | Purpose |
|---|---|---|
| ChatGPT | OpenAI | Technical learning, project planning, system design, code generation, debugging, testing, result analysis, and report writing |
| Gemini 2.5 Flash | Google | Initial model selection and Vertex AI connectivity testing |
| Gemini 3.8 Flash | Google | LLM-based decision-making and function calling in the final Checkout Agent implementation |
| Google Gen AI SDK | Google | Integration between Checkout Agent v2 and Vertex AI |

ChatGPT was used across multiple development sessions. The exact underlying model versions used in individual historical conversations have not yet been fully verified.

Gemini was used as a runtime component of Checkout Agent v2, while ChatGPT was used as a development and writing assistant.

## 3. Scope of AI Assistance

### 3.1 Technical Learning and Project Planning

ChatGPT was used to:

- Explain cloud computing and software engineering concepts.
- Interpret project requirements.
- Develop the project implementation plan and development milestones.
- Explain unfamiliar libraries, APIs, commands, and source code.
- Review implementation progress and identify remaining tasks.

### 3.2 Google Cloud Setup and Deployment

ChatGPT provided technical guidance and generated configuration examples and commands related to:

- Google Cloud project configuration.
- Google Kubernetes Engine deployment.
- Online Boutique deployment using Skaffold.
- Vertex AI configuration and authentication.
- Docker containerization and Artifact Registry.
- Kubernetes Deployments, Services, ConfigMaps, and Secrets.
- MongoDB Atlas connectivity.
- Cloud Monitoring and Cloud Logging.

The author executed deployment commands, configured cloud resources, inspected deployment results, and performed troubleshooting with AI assistance.

### 3.3 System Architecture and Agent Design

ChatGPT contributed to the discussion, design, and refinement of:

- Checkout Service v2 architecture.
- LLM-driven tool selection and function calling.
- Python-based tool dispatching.
- Separation of LLM decisions from deterministic business operations.
- Execution state management.
- MongoDB document schema and checkpoint persistence.
- Business invariant validation.
- Definition–Use pair coverage instrumentation.
- Correctness and data consistency evaluation.
- Canary migration and automatic rollback architecture.

AI assistance included architectural recommendations, design alternatives, workflow descriptions, and design documentation.

### 3.4 Code Generation and Implementation

ChatGPT generated and revised portions of the project's source code, tests, scripts, and configuration files.

AI assistance covered the following implementation areas:

| Component | Nature of AI Assistance |
|---|---|
| Checkout Agent | Decision loop, function calling, tool dispatching, and execution logic |
| Backend Tools | Python wrappers for backend gRPC services |
| State Management | Execution state initialization and management |
| MongoDB Persistence | Database operations and execution record management |
| Checkpoint Monitoring | Checkpoint definitions and persistence logic |
| Business Invariants | Validation rules and implementation |
| DU-pair Coverage | Instrumentation and coverage recording |
| Evaluation | Correctness, data consistency, and coverage calculation |
| Canary Controller | Traffic configuration, promotion, and rollback scripts |
| Rollback Monitor | Log processing, error-rate calculation, and rollback control |
| Monitoring | Structured logging and custom metric export |
| Deployment | Docker and Kubernetes configuration |
| Continuous Integration | GitHub Actions testing workflow |
| Testing | Test design, test code generation, and debugging |
| Experimental Analysis | Cost calculation and result visualization scripts |

AI-generated code was used as part of the implementation rather than solely as a learning reference.

### 3.5 Testing and Debugging

ChatGPT was used to:

- Design unit tests and integration tests.
- Generate and revise test implementations.
- Interpret error messages, logs, and test results.
- Identify potential implementation defects.
- Suggest debugging procedures and code modifications.
- Explain the purpose and behavior of individual code statements.

The author executed tests, inspected results, and reviewed and integrated code changes with AI assistance.

### 3.6 Experimental Evaluation and Result Analysis

ChatGPT assisted with:

- Experimental scenario design.
- Definition of evaluation metrics and acceptance criteria.
- Interpretation of experimental logs.
- Calculation and comparison of performance metrics.
- Analysis of canary traffic distribution.
- Interpretation of automatic rollback results.
- Model token usage and cost estimation.
- Generation of result analysis scripts, tables, and figures.
- Identification and discussion of experimental limitations.

The reported experimental measurements were obtained from project executions, application logs, load generator results, and Google Cloud monitoring and billing information.

AI was used to assist in processing and interpreting these measurements.

### 3.7 Report Writing, Presentation, and Documentation

ChatGPT was extensively used in preparing written project materials.

Its contributions included:

- Organizing the Final Project Report.
- Generating and revising report paragraphs based on project implementation and experimental results.
- Drafting technical descriptions, methodology, discussion, and limitations.
- Generating and formatting LaTeX tables and mathematical expressions.
- Preparing presentation content and presentation scripts.
- Generating and revising README files and execution manuals.
- Preparing system design documentation.
- Reviewing grammar, terminology, and technical consistency.

Portions of the submitted Final Project Report were drafted by ChatGPT and subsequently reviewed and incorporated by the author.

AI assistance was therefore not limited to grammar correction or language polishing.

ChatGPT also assisted in drafting and organizing this supplementary AI usage disclosure.

## 4. Human Contribution and Verification

The author participated in the project through technical learning, design discussion, implementation review, code integration, cloud deployment, testing, experimental execution, result verification, and presentation.

Human verification activities included:

- Reviewing source code and understanding implementation logic.
- Executing local and cloud-based tests.
- Configuring and deploying application components.
- Inspecting application logs and database records.
- Running baseline, canary migration, and automatic rollback experiments.
- Reviewing experimental measurements and generated figures.
- Evaluating implementation limitations.
- Presenting and demonstrating the implemented system.

The author remains responsible for the submitted implementation, technical decisions, experimental results, and written materials.

Human verification does not imply that all source code or report text was independently generated without AI assistance.

## 5. Prompt and Context Artifact Management

Significant AI-assisted development activities were conducted through ChatGPT conversations, including:

| Conversation | Main Scope |
|---|---|
| COEN6313 Project: Google Cloud Setup & Online Boutique Deployment | Cloud setup, deployment, configuration, and implementation guidance |
| Project Progress Review | Project implementation review, experimental evaluation, report writing, and documentation |

Significant prompts and associated AI-generated outputs are retained in the original ChatGPT conversation history.

Selected historical prompts are being organized in the [AI Prompt Log](./AI_PROMPT_LOG.md).

The prompt archive is retrospective and may not contain every historical interaction.

Runtime prompts, tool definitions, and function-calling context used by Checkout Agent v2 are maintained in the application implementation.

## 6. Attribution of AI-Generated Artifacts

AI contributed to multiple source code files, configuration files, experimental analysis scripts, and written documents.

A complete artifact-level attribution record has not yet been established for all historical AI-generated contributions.

This disclosure acknowledges the broader scope of AI assistance. Additional artifact-level annotations should be based on verified historical records rather than assumptions about individual files or code statements.

## 7. Reproducibility and Responsible AI Usage

The project maintains source code, deployment configurations, execution manuals, experimental results, and generated figures to support reproducibility.

However, exact reproduction of all historical ChatGPT outputs cannot currently be guaranteed because the complete prompt history, conversation context, and model versions have not yet been fully documented.

AI-generated technical content requires human review and validation. The author acknowledges that AI assistance may introduce incorrect assumptions, implementation defects, inaccurate explanations, or inconsistencies in written documentation.

## 8. Supplementary Disclosure Statement

This document supplements the AI-assisted development statement included in the submitted Final Project Report.

The original statement acknowledged ChatGPT assistance in technical learning, design discussion, code generation and review, debugging, result analysis, and documentation.

This supplementary document provides a more explicit description of the extent of AI assistance, including code generation, cloud configuration, experimental analysis, and the drafting and revision of report content.

It also identifies limitations in the existing AI usage records and artifact-level attribution.

This document is a retrospective supplementary disclosure and does not replace the originally submitted report.