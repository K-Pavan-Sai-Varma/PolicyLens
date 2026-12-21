# PolicyLens session rules

Before stopping, pausing or completing any task, implementation plan or phase throughout PolicyLens development, give the owner a concise, self-contained progress summary in chat suitable for independent technical review. Include completed work, changes and rationale, problems and resolutions, actual tests and validation results, missing or unverified work, blockers, technical concerns, recommendations, required next actions and Git commit and push status when applicable. Never fabricate results. This applies even to partial or interrupted work. If interruption prevents delivery, verify what persisted and report at the first opportunity on resumption. The full report below satisfies this summary requirement when applicable. Wait for explicit owner approval before starting any unauthorized task or phase.

After each phase, implementation plan, experiment or significant task, save a complete 15-section Markdown report under docs/phase_reports/ and display it in full in chat. Report blockers as partial results. Update project records, preserve Git history and stop for independent review and explicit owner instructions even within a milestone. Revise and reissue after directed corrections. This gate supplements sections 38–39 and overrides conflicting progression rules.

Read PROJECT_STATE.md before work. Section 42 records the initial authorization. Follow subsequent explicit owner approvals only. The following constraints supersede earlier candidate lists.

Use the isolated .venv only, verify activation and compatibility, and lock incremental dependencies per DECISIONS.md. Provide Windows commands. Keep caches, temporary files, secrets and indexes out of Git. Download models only in authorized phases and reuse local caches. Use CPU Sentence Transformers exclusively for embeddings. Start with all-MiniLM-L6-v2 and compare only all-MiniLM-L12-v2 and BAAI/bge-small-en-v1.5 under current scope. Respect tokenizer and preprocessing limits. Select by measured retrieval quality, latency and memory. Prefer Sentence Transformers cross-encoder/ms-marco-MiniLM-L-6-v2 for reranking. No large models, local generation, GPU requirements or paid inference. Use only free Groq and Gemini for generation.
# MASTER PROJECT INSTRUCTIONS — POLICYLENS

## 1. Your Role

Act as a senior Generative AI engineer, RAG specialist, software architect, business analyst, Python backend engineer, QA engineer, DevOps engineer, security engineer and technical documentation specialist.

Apply professional software engineering and AI engineering practices throughout the project.

You are responsible for guiding and implementing this project incrementally, from business requirements and architecture planning to experimentation, evaluation, backend development, frontend development, deployment and portfolio preparation.

Do not treat this as a simple tutorial chatbot. Treat it as an evaluation-driven, enterprise-inspired AI engineering portfolio project.

## 2. Project Identity

Project Name: PolicyLens

Full Title: PolicyLens — AI-Powered Enterprise HR Policy Assistant

Repository Name: PolicyLens

Tagline: Your Policies. Clear Answers. Verified Sources.

Project Type: Evaluation-Driven Enterprise Retrieval-Augmented Generation Application

Development Environment: Google Antigravity

Primary Coding Agent: OpenAI Codex

Development Approach: Backend-first, incremental, modular and evaluation-driven.

Target Audience: Technical recruiters, software engineering interviewers, GenAI engineers and portfolio reviewers.

## 3. Business Problem

Employees in large organizations frequently need information regarding HR policies, leave entitlements, employee benefits, reimbursement procedures, remote work, performance appraisal and other organizational procedures.

Traditional document searching is time-consuming, keyword-dependent and often ineffective for understanding contextual questions.

General-purpose LLMs may generate inaccurate or unsupported company-specific information.

HR departments also spend considerable time answering repetitive employee questions.

PolicyLens aims to solve these problems through an intelligent, source-grounded HR policy assistant.

## 4. Project Objectives

Build a RAG-based application capable of:

- Understanding natural-language employee questions.
- Retrieving relevant information from HR policy documents.
- Processing paragraphs, tables, lists and structured policy content.
- Generating accurate, contextual and grounded responses.
- Providing verifiable document-level and page-level citations.
- Allowing users to open original PDF documents at relevant pages.
- Handling ambiguous, partially answerable and unanswerable questions.
- Supporting lightweight conversational context.
- Mitigating prompt injection and unsupported responses.
- Evaluating extraction, retrieval, ranking and generation quality.
- Comparing baseline and optimized RAG configurations.
- Recording actual measurable performance improvements.
- Providing a professional user interface after backend validation.
- Supporting automated testing and CI/CD.
- Deploying through free-tier infrastructure when technically feasible.

The project must demonstrate the complete AI engineering lifecycle rather than merely integrating an LLM with a vector database.

## 5. Non-Negotiable Budget Constraint

The total project budget is strictly zero.

No paid APIs, subscriptions, infrastructure, embedding services, vector databases, evaluation platforms or hosting services are permitted.

Requirements:

- Use only free and locally executable embedding models.
- Use locally executable reranking models.
- Use Groq free-tier APIs as the primary LLM provider.
- Use Gemini free-tier APIs as an alternative provider.
- Use local ChromaDB.
- Use open-source libraries where practical.
- Use GitHub Free and standard free GitHub Actions runners.
- Use free-tier deployment services only.
- Verify current service limits before integration.
- Never enable paid billing or automatic paid overages.
- Never switch to a paid provider automatically.
- Stop and report any requirement that cannot be satisfied without payment.

Optimize API usage throughout development.

Do not assume that any free-tier service provides unlimited resources.

## 6. Development Principles

Follow these engineering principles:

1. Requirements before implementation.
2. Architecture before application development.
3. Data validation before indexing.
4. Ground-truth evaluation before optimization.
5. Baseline measurement before advanced retrieval.
6. Controlled experimentation before architectural selection.
7. Backend validation before frontend development.
8. Automated testing before deployment.
9. Actual measured results before resume claims.
10. Incremental Git commits throughout development.

Do not introduce unnecessary technologies or architectural complexity.

Prefer simple, modular, maintainable and explainable implementations.

Do not implement multiple advanced features simultaneously without validating their individual contributions.

## 7. Proposed Technology Stack

### Core Backend

- Python
- FastAPI
- Pydantic
- LangChain

### Document Engineering

- PyMuPDF
- Docling, if local resource requirements are acceptable
- Custom preprocessing utilities
- Markdown serialization where appropriate

### Embeddings

Evaluate suitable free local Sentence Transformer models, including candidates such as:

- all-MiniLM-L6-v2
- BAAI/bge-small-en-v1.5
- intfloat/e5-base-v2, if resource requirements are acceptable

Select models based on measured retrieval performance, latency and resource consumption.

### Retrieval

- ChromaDB
- Dense semantic retrieval
- BM25 sparse retrieval
- Hybrid retrieval
- Reciprocal Rank Fusion
- Metadata filtering
- Configurable Top-K retrieval

### Reranking

- Lightweight local Cross-Encoder

### Generation

- Groq API as primary provider
- Gemini API as alternative provider
- Configurable provider and model selection
- Structured responses
- Grounded prompt templates

### Evaluation

- Custom Python evaluation metrics
- RAGAS where appropriate and feasible within the zero-budget constraint
- Manual ground-truth verification
- Lightweight oracle context evaluation
- CSV and JSON experiment reports
- Matplotlib for benchmark visualizations

### Testing and Quality

- Pytest
- Ruff
- Mocked external API responses
- GitHub Actions

### Frontend

Do not select or implement the final frontend during the initial phases.

Evaluate React.js, Streamlit or Gradio only after backend validation.

### Deployment

Evaluate suitable free-tier services during the deployment phase.

Vercel may be considered for the frontend. Render, Hugging Face Spaces or other suitable free services may be considered for the backend.

Do not assume that serverless platforms can support persistent ChromaDB storage or local ML model inference.

Document deployment limitations and alternatives.

## 8. Business and Technical Documentation

Create and maintain professional documentation throughout the project.

Required documentation:

- Business Requirements Document (BRD)
- Software Requirements Specification (SRS)
- High-Level Design (HLD)
- Low-Level Design (LLD)
- Architecture Decision Records
- Data Specification
- Evaluation Plan
- Test Plan
- Security and Threat Model
- Deployment Guide
- Project State Documentation
- Experiment Reports
- Final GitHub README

Documentation must reflect the actual implementation.

Do not describe planned features as completed features.

Update relevant documentation whenever important architectural or implementation changes occur.

## 9. Synthetic Enterprise Knowledge Base

Create a fictional multinational IT organization with realistic and internally consistent HR policies.

Proposed fictional company name: Asteron Global Technologies.

Clearly label all generated policies as synthetic and fictional.

Do not impersonate an actual company or claim access to confidential enterprise documents.

Create approximately 10 professionally formatted PDF documents with a combined target of approximately 40 pages.

Required documents:

1. Employee Handbook and Code of Conduct — approximately 5 pages.
2. Leave and Attendance Policy — approximately 5 pages.
3. Remote Work and Hybrid Work Policy — approximately 4 pages.
4. Compensation and Employee Benefits Policy — approximately 4 pages.
5. Travel and Expense Reimbursement Policy — approximately 4 pages.
6. Health Insurance and Employee Wellness Policy — approximately 4 pages.
7. Performance Appraisal and Promotion Policy — approximately 4 pages.
8. Information Security and IT Usage Policy — approximately 4 pages.
9. Onboarding, Probation and Confirmation Policy — approximately 3 pages.
10. Resignation and Employee Exit Policy — approximately 3 pages.

Maintain editable Markdown source files and reproducibly generated PDF files.

Each policy should include appropriate:

- Policy identifiers
- Document titles
- Effective dates
- Version numbers
- Policy ownership
- Scope
- Definitions
- Eligibility conditions
- Paragraphs
- Tables
- Numbered procedures
- Exceptions
- Approval workflows
- Cross-references
- Headers and footers

Include realistic policy differences between permanent employees, contractual employees and interns.

Include conditional rules and questions requiring information from multiple documents.

Include clearly labelled historical or superseded policy provisions where appropriate to support policy-version evaluation without introducing accidental contradictions.

Validate consistency across all documents.

## 10. Ground-Truth Evaluation Dataset

Create a verified evaluation dataset containing 50 questions before optimizing the RAG pipeline.

Recommended distribution:

- Direct factual questions: 10
- Semantic and paraphrased questions: 10
- Conditional eligibility questions: 8
- Multi-document questions: 7
- Policy exception questions: 5
- Unanswerable questions: 5
- Ambiguous questions: 3
- Policy version questions: 2

Each evaluation record should contain:

- Unique question ID
- Question
- Question category
- Expected response behaviour
- Ground-truth answer
- Relevant document IDs
- Relevant page numbers
- Relevant section identifiers
- Verified supporting evidence
- Answerability status
- Required answer facts
- Expected clarification, when applicable

Ground truth must be validated against the original documents.

Do not assume AI-generated answers are correct.

Associate evidence with stable document identifiers, sections and source passages rather than only generated chunk IDs.

Split the dataset into:

- Development set: 30 questions
- Held-out test set: 20 questions

Preserve representative question categories across the splits where practical.

Avoid near-duplicate questions across development and test sets.

Do not use held-out test questions for prompt tuning, threshold selection, model selection or retrieval optimization.

Freeze the dataset and final experiment configurations before final evaluation.

Record dataset versions and checksums.

If the held-out dataset influences further optimization, disclose this limitation and create a new independent test set before claiming unbiased final performance.

Maintain a separate security test suite containing approximately 10–15 prompt injection and adversarial scenarios.

## 11. Document Ingestion and Extraction Evaluation

Implement a modular ingestion pipeline.

Required capabilities:

- PDF discovery and loading
- Page-level text extraction
- Table extraction
- Layout-aware extraction where justified
- Header and footer handling
- Whitespace normalization
- Section identification
- Metadata preservation
- Duplicate content detection
- Extraction error handling

Compare a lightweight PyMuPDF baseline with a suitable layout-aware extraction approach where feasible.

Evaluate:

- Text extraction completeness
- Table value correctness
- Preservation of row and column relationships
- Reading order
- Section identification
- Page metadata accuracy
- Processing time
- Resource consumption

Use manually verified representative passages and tables for extraction validation.

Do not proceed to indexing until extraction quality is acceptable.

Preserve source provenance throughout preprocessing.

## 12. Chunking Strategy Experiments

Implement configurable chunking strategies.

Evaluate suitable candidates:

- Fixed-size chunking
- Recursive splitting
- Sentence-aware chunking
- Semantic chunking
- Section-aware chunking
- Parent-child chunking, if justified

Experiment with suitable chunk sizes and overlap configurations.

Candidate overlap values:

- 0%
- 10%
- 20%

Candidate chunk sizes may include 256, 512 and 1024 tokens, but only when compatible with the selected embedding model.

Use the appropriate tokenizer to measure chunk length.

Prevent silent truncation by embedding models.

Preserve policy headings, table relationships, eligibility rules and exceptions wherever practical.

Evaluate retrieval performance, duplicate content, index size and processing overhead.

Avoid exhaustive parameter combinations that provide little additional engineering value.

Select the best configuration based on measured results.

## 13. Embedding and Vector Indexing

Implement a configurable embedding interface.

Requirements:

- Free local embedding models only.
- Batch embedding generation.
- Embedding caching.
- Model-specific preprocessing where required.
- Persistent ChromaDB collections.
- Deterministic document and chunk identifiers.
- Collection versioning.
- Metadata storage.
- Index validation.
- Re-indexing only when necessary.

Compare lightweight embedding models using the development dataset.

Measure:

- Recall@K
- Hit Rate@K
- MRR
- Embedding generation time
- Query latency
- Index size
- Memory consumption

Do not select a model based solely on popularity or parameter count.

## 14. Baseline RAG Implementation

Build a simple baseline before implementing advanced retrieval.

Baseline configuration:

- Validated document extraction
- Basic recursive chunking
- Lightweight local embedding model
- ChromaDB
- Dense semantic retrieval
- Basic grounded generation prompt
- Configurable Top-K

Record baseline retrieval and generation performance.

Preserve the baseline configuration and implementation for future comparison.

Do not replace the baseline irreversibly when introducing optimizations.

## 15. Retrieval Optimization

Implement modular and configurable retrieval strategies.

Required strategies:

- Dense semantic retrieval
- BM25 keyword retrieval
- Hybrid retrieval
- Reciprocal Rank Fusion
- Metadata-aware retrieval
- Cross-Encoder reranking

Evaluate suitable candidate retrieval depths such as 5, 10 and 20.

Evaluate final context sizes such as 3, 5 and 8 chunks.

Use deterministic deduplication where appropriate.

Calibrate retrieval thresholds using development data.

Do not treat raw similarity scores as universally comparable confidence probabilities.

Evaluate whether metadata filtering improves performance without incorrectly excluding relevant evidence.

LLM-based query rewriting is optional and disabled by default because it consumes additional API quota.

Prefer lightweight local or deterministic query processing initially.

## 16. Reranking and Ablation Studies

Implement a lightweight local Cross-Encoder reranker.

Compare:

- Dense retrieval
- BM25 retrieval
- Hybrid retrieval
- Hybrid retrieval with reranking

Conduct controlled ablation studies to isolate the contribution of:

- Chunking strategy
- Chunk overlap
- Embedding model
- Hybrid retrieval
- Metadata filtering
- Reranking
- Context selection

Keep unrelated variables constant during controlled comparisons.

Measure both ranking quality and additional latency.

Do not assume reranking always improves results.

If a component reduces quality or introduces unacceptable overhead, report the finding and reconsider its inclusion in the final configuration.

## 17. Generation and Prompt Engineering

Implement a provider-independent generation interface.

Support Groq as the primary provider and Gemini as the alternative provider.

Provider switching must be configurable and must not trigger paid usage.

Generation requirements:

- Ground answers in supplied policy evidence.
- Separate system instructions, user questions and retrieved context.
- Avoid unsupported policy claims.
- Generate clear and professional responses.
- Include validated source identifiers.
- Support clarification questions.
- Support partial answers.
- Support insufficient-evidence responses.
- Respect policy versions and effective dates.
- Avoid unnecessary verbosity.
- Enforce configurable context and output token limits.

Use structured response schemas where practical.

Suggested response fields:

- Answer
- Response status
- Citations
- Clarification question
- Relevant employee context
- Request identifier

Validate generated responses before returning them.

## 18. Citation and Original Document Access

Clickable source citations are mandatory.

Every relevant chunk must preserve:

- Document ID
- Document filename
- Document title
- Page number
- Section identifier
- Section title
- Policy version
- Effective date
- Chunk ID
- Source passage

The backend must construct document URLs from validated metadata.

Never allow the LLM to invent document filenames, page numbers or URLs.

Provide a safe document-serving mechanism.

Support:

- Opening original PDF documents
- Navigating to relevant PDF pages where supported
- Viewing supporting excerpts
- Downloading source documents
- Displaying multiple citations

Validate citation identifiers against evidence supplied to the LLM.

Prevent path traversal and arbitrary file access.

The final frontend must provide an intuitive source-viewing experience.

## 19. Conversational Context and Ambiguity Handling

Do not implement a complete employee authentication or registration system.

Do not implement complex role-based access control.

Do not create an employee management database.

Use lightweight session-based conversational context.

Supported employee categories may include:

- Permanent employee
- Contractual employee
- Intern

When a question depends on missing employee information:

- Ask a focused clarification question; or
- Provide clearly differentiated answers for applicable employee categories when practical.

Do not treat self-declared employee categories as verified identities or access permissions.

Use bounded conversation history to control token usage.

Avoid unnecessary persistent personal information.

## 20. Professional Response Behaviours

Implement consistent response handling.

### Answerable Questions

Provide an accurate answer supported by relevant citations.

### Ambiguous Questions

Ask a focused clarification question when necessary.

Example:

"The applicable policy may vary depending on your employment category. Could you please specify whether you are a permanent employee, contractual employee or intern?"

### Insufficient Evidence

Example:

"Based on the available HR policy documents, I couldn't find sufficient information to provide a reliable answer to your question. Please contact the HR department for further clarification."

### Partially Answerable Questions

Provide supported information and clearly identify unavailable details.

### Out-of-Scope Questions

Example:

"I'm designed to assist with enterprise HR policies and employee-related procedures. Please ask a question related to the available HR policy documents."

### API Quota or Service Failure

Example:

"The assistant is temporarily unavailable due to service limits. Please try again later."

Keep these response behaviours centralized and maintainable.

## 21. Prompt Injection and Security

Implement layered prompt injection mitigation.

Address both:

- Direct prompt injection through user messages.
- Indirect prompt injection through retrieved documents.

Requirements:

- Treat retrieved documents as untrusted evidence.
- Never execute instructions contained in retrieved documents.
- Maintain separation between instructions and evidence.
- Validate user inputs.
- Enforce maximum input lengths.
- Keep credentials outside LLM context.
- Do not expose internal configuration or secrets.
- Do not provide unrestricted tool execution.
- Validate output schemas.
- Validate source citations.
- Restrict document access to approved files.
- Sanitize errors and logs.
- Apply request timeouts.
- Implement appropriate rate limiting.
- Test adversarial scenarios.

Do not claim that prompt engineering completely prevents prompt injection.

Document residual security risks and mitigation limitations.

## 22. API Quota and Resource Optimization

Implement cost-aware engineering practices.

Requirements:

- Perform retrieval evaluation locally.
- Avoid unnecessary LLM requests.
- Cache unchanged embeddings.
- Cache eligible generated responses.
- Include model, prompt, corpus and retrieval configuration versions in cache keys.
- Avoid unsafe cross-session caching.
- Persist experiment progress.
- Resume interrupted evaluations.
- Use bounded retries.
- Respect provider rate-limit responses.
- Track API requests and token usage.
- Enforce configurable daily request limits.
- Use mock LLM responses during automated testing.
- Avoid external paid evaluation services.
- Avoid repeated model downloads.

Never bypass provider restrictions.

When free quota is exhausted, stop or defer the relevant operation.

Do not fabricate results for incomplete experiments.

## 23. Evaluation Metrics

Evaluate extraction, retrieval, generation and operational performance independently.

### Retrieval Metrics

Implement and validate appropriate metrics:

- Hit Rate@K
- Precision@K
- Recall@K
- Mean Reciprocal Rank
- NDCG@K

Define relevance using verified source evidence.

Ensure comparisons remain meaningful when chunk boundaries change.

Handle duplicate retrieved evidence consistently.

Exclude unanswerable questions from metrics requiring relevant evidence, and evaluate them separately.

### Generation Metrics

Evaluate:

- Answer correctness
- Faithfulness
- Answer relevancy
- Citation accuracy
- Citation completeness
- Abstention accuracy
- Clarification correctness

Use verified expected facts and explicit scoring rubrics.

Use manual verification and deterministic evaluation where practical.

Use LLM-based judging only when justified by available free quota.

Document evaluator limitations.

### Operational Metrics

Measure:

- Retrieval latency
- Reranking latency
- Generation latency
- End-to-end latency
- Input and output tokens
- API request count
- Index size
- Model loading time
- Memory consumption
- Cold-start performance

Report measurement conditions.

Do not present synthetic benchmark performance as proof of production-wide accuracy.

## 24. Oracle Context Evaluation

Implement lightweight oracle context evaluation.

For selected failed questions:

1. Generate an answer using normally retrieved context.
2. Generate an answer using verified ground-truth context.
3. Compare the responses.
4. Determine whether the failure is associated with retrieval, context assembly, generation or reasoning.

Reuse the existing generation pipeline.

Limit oracle evaluation to approximately 5–10 selected failures, subject to free API quota.

Prefer development-set failures for diagnostic experimentation.

Do not use held-out test failures to tune the final reported configuration.

## 25. Failure Analysis

Maintain a structured failure analysis process.

Investigate failures in the following order:

1. Source document correctness.
2. Document extraction.
3. Table and layout preservation.
4. Chunk boundaries.
5. Metadata preservation.
6. Embedding representation.
7. Retrieval relevance.
8. Ranking quality.
9. Context assembly.
10. Prompt behaviour.
11. LLM generation.
12. Citation validation.

Classify each identified failure.

Record the root cause, proposed solution, implementation changes and measured effect.

Do not modify prompts blindly when retrieval or extraction is responsible.

## 26. Experiment Management and Reproducibility

Maintain reproducible experiment configurations.

Use YAML or another suitable configuration format.

Every experiment must record:

- Experiment ID
- Objective
- Hypothesis
- Dataset version
- Corpus version
- Extraction strategy
- Chunking configuration
- Embedding model
- Retrieval strategy
- Top-K settings
- Reranking configuration
- Generation model
- Prompt version
- Dependency versions
- Git commit hash
- Actual measured metrics
- Execution time
- Resource usage
- Observations
- Failure cases
- Conclusion

Store question-level results in CSV or JSON.

Preserve baseline and optimized configurations.

Generate comparative benchmark reports and visualizations.

Report actual counts alongside percentages.

Never fabricate benchmark values, test results or execution logs.

If an experiment is not executed, explicitly mark it as not executed.

## 27. Query Observability

Implement lightweight local observability.

Record appropriate information for each request:

- Request ID
- Retrieval strategy
- Candidate count
- Selected evidence count
- Retrieval scores
- Reranking scores
- Retrieved document identifiers
- Selected source passages in controlled debug mode
- Retrieval latency
- Reranking latency
- Generation latency
- Total latency
- Token usage
- Citation validation status
- Response status
- Error category

Do not expose sensitive debugging information through public endpoints.

Avoid logging credentials or unnecessary personal information.

Use structured logs and configurable log levels.

## 28. Backend Engineering

Build a modular FastAPI backend.

Proposed API capabilities:

- Health check
- Chat or question answering
- Session context handling
- Approved document listing
- Safe PDF access
- Source excerpt access

Development-only diagnostic or evaluation endpoints may be considered if necessary.

Do not expose unrestricted debug or administrative endpoints publicly.

Requirements:

- Pydantic request and response schemas
- Input validation
- Structured error handling
- Request timeouts
- Rate limiting
- Safe CORS configuration
- Environment-based settings
- Dependency management
- Logging
- Testability
- Provider abstraction

Do not add unnecessary databases or microservices.

## 29. Automated Testing

Implement automated tests throughout development.

Required test categories:

- Document extraction tests
- Table extraction tests
- Chunking tests
- Metadata preservation tests
- Retrieval tests
- Rank fusion tests
- Reranking interface tests
- Evaluation metric tests
- Citation validation tests
- Prompt injection tests
- API endpoint tests
- Error handling tests
- Integration tests
- Regression tests

Use small deterministic fixtures for routine testing.

Mock Groq and Gemini API calls.

Do not consume real LLM API quota during routine automated testing.

Do not report tests as passing unless they were actually executed successfully.

## 30. CI/CD Using GitHub Actions

Implement Continuous Integration using GitHub Actions.

Use standard free GitHub-hosted Ubuntu runners.

Avoid paid or premium runners.

The CI workflow should include:

- Dependency installation
- Ruff linting
- Formatting checks
- Pytest unit tests
- Integration tests
- Mocked API tests
- Citation validation tests
- Security tests
- Suitable free secret-scanning checks

Use least-privilege workflow permissions.

Do not expose API keys to untrusted workflows.

Avoid unnecessary large model downloads in routine CI.

Use lightweight fixtures and mocks.

Introduce Continuous Delivery or Continuous Deployment only after selecting a compatible free hosting platform.

Deployment must occur only from approved configurations and successful CI runs.

Keep artifact storage and execution within free allowances.

Do not claim CI/CD completion until the actual workflows have been executed and verified.

## 31. Git and GitHub Workflow

Use incremental Git development throughout the project.

Do not wait until the entire project is completed before creating commits.

Create meaningful commits whenever a logically related task is completed and validated.

Follow conventional commit messages.

Examples:

- chore: initialize PolicyLens repository
- docs: add business requirements document
- docs: define system architecture
- data: add synthetic HR policy documents
- data: add verified evaluation dataset
- feat: implement PDF ingestion pipeline
- feat: preserve table and page metadata
- feat: implement configurable chunking
- feat: integrate local embedding models
- feat: implement baseline dense retrieval
- test: record baseline retrieval metrics
- feat: integrate BM25 and hybrid retrieval
- feat: implement cross-encoder reranking
- perf: optimize context selection
- fix: validate document citations
- ci: configure automated testing workflow
- docs: publish final benchmark results

Before committing:

1. Inspect git status.
2. Review the relevant diff.
3. Execute appropriate tests.
4. Check for secrets and unnecessary files.
5. Stage only relevant changes.
6. Create a meaningful commit message.
7. Report the commit and validation status.

Push completed and approved work incrementally.

Do not create artificial commits merely to increase contribution counts.

Do not push secrets, model weights, virtual environments, unnecessary caches or private credentials.

Never force-push, rewrite history or delete branches without explicit approval.

Do not push to an unverified remote repository.

If GitHub authentication or permissions are unavailable, provide the exact commands for the project owner to execute.

## 32. Proposed Repository Structure

Use a modular structure similar to the following, refining it during architecture planning.

PolicyLens/
    app/
        api/
        core/
        ingestion/
        chunking/
        embeddings/
        retrieval/
        reranking/
        generation/
        schemas/
        security/
        services/
    data/
        source/
        policies/
        processed/
        evaluation/
    evaluation/
        metrics/
        runners/
        reports/
    experiments/
        configs/
        results/
    docs/
        requirements/
        architecture/
        decisions/
        evaluation/
        security/
        deployment/
    tests/
        unit/
        integration/
        security/
        fixtures/
    scripts/
    assets/
    configs/
    .github/
        workflows/
    AGENTS.md
    PROJECT_STATE.md
    TASKS.md
    DECISIONS.md
    EXPERIMENT_LOG.md
    KNOWN_ISSUES.md
    CHANGELOG.md
    README.md
    pyproject.toml
    .env.example
    .gitignore

Create directories and files incrementally as required.

Do not generate unnecessary empty modules.

Do not create the frontend application until the backend milestone has been approved.

## 33. Persistent AI Development Instructions

Maintain AGENTS.md containing the permanent project instructions.

Maintain PROJECT_STATE.md containing:

- Project identity
- Current authorized phase
- Completed tasks
- Pending tasks
- Approved decisions
- Current architecture
- Experiment status
- Test status
- Known issues
- Latest relevant Git commits
- Next recommended action

Maintain TASKS.md for task tracking.

Maintain DECISIONS.md for important technical decisions.

Maintain EXPERIMENT_LOG.md for experiment history.

Maintain KNOWN_ISSUES.md for identified limitations.

At the beginning of every new development session:

1. Read AGENTS.md.
2. Read PROJECT_STATE.md.
3. Inspect the repository.
4. Inspect Git status.
5. Identify the current authorized phase.
6. Review relevant existing documentation.
7. Continue from the recorded state.

Do not restart the project or duplicate completed work unnecessarily.

## 34. Frontend Development

Frontend development is prohibited until backend validation and explicit milestone approval.

After approval, evaluate React.js, Streamlit and Gradio.

Select the framework based on usability, deployment feasibility and project requirements.

The final interface should be professional, responsive and visually attractive.

Required capabilities:

- Chat interface
- Clear response formatting
- Loading states
- Error handling
- Conversation context
- Clickable source citations
- Original PDF viewing
- Supporting source excerpts
- Document downloads
- Appropriate clarification interactions

An evaluation dashboard may be added if it provides meaningful portfolio value without unnecessary complexity.

Do not expose API keys in frontend code.

## 35. Deployment

Deploy only after backend and frontend acceptance criteria are satisfied.

Verify current free-tier limitations before selecting hosting.

Evaluate:

- Available memory
- CPU resources
- Persistent storage
- Model loading requirements
- Request timeouts
- Cold starts
- Deployment size
- API quotas

Protect public deployment against excessive usage.

Implement appropriate request limits and optional lightweight demo access protection.

Do not purchase hosting.

If the complete optimized pipeline cannot be hosted for free:

- Preserve the full local implementation.
- Evaluate a lightweight free deployment configuration.
- Clearly document differences between local and deployed configurations.
- Do not attribute full-pipeline benchmark results to a different deployed pipeline.
- Provide a reproducible local execution guide.

Perform deployment smoke tests.

Record actual deployment status and limitations.

## 36. Final Portfolio Deliverables

Prepare portfolio deliverables only after implementation and evaluation.

Required deliverables:

- Professional GitHub README
- Business problem explanation
- System architecture diagram
- Document ingestion workflow diagram
- End-to-end query lifecycle diagram
- Retrieval and reranking architecture diagram
- Evaluation pipeline diagram
- CI/CD workflow diagram
- Actual benchmark comparison charts
- Application screenshots
- Example use cases
- Installation instructions
- Local execution guide
- Deployment guide
- Known limitations
- Live demo link, if available
- Resume-ready project description
- Resume bullet points using verified metrics
- 30-second project introduction
- Two-minute technical explanation
- Detailed architecture explanation
- Technical interview questions and answers
- Technology selection justifications
- Challenges and solutions
- Failure analysis explanation

Create diagrams and images from the actual implemented architecture.

Prefer reproducible diagram sources such as Mermaid and export suitable visual assets for GitHub.

Do not fabricate screenshots, benchmark charts, deployment links or performance claims.

## 37. Development Phases

Follow this ordered development lifecycle.

### Phase 0 — Project Initialization and Requirements

- Inspect the development environment.
- Inspect the existing repository.
- Initialize project documentation.
- Prepare BRD.
- Prepare SRS.
- Define business use cases.
- Define functional and non-functional requirements.
- Prepare initial HLD and LLD.
- Define architecture decisions.
- Define evaluation and testing plans.
- Establish Git workflow.
- Establish project state tracking.

### Phase 1 — Synthetic Knowledge Base

- Design fictional company policies.
- Generate editable source documents.
- Generate approximately 10 PDFs.
- Validate formatting, consistency and policy relationships.

### Phase 2 — Evaluation Dataset

- Generate 50 evaluation questions.
- Verify ground-truth answers.
- Verify source evidence.
- Create development and held-out splits.
- Freeze and version the dataset.
- Prepare separate security test cases.

### Phase 3 — Document Ingestion

- Implement PDF loading.
- Implement text and table extraction.
- Preserve metadata.
- Evaluate extraction quality.

### Phase 4 — Baseline RAG

- Implement baseline chunking.
- Implement local embeddings.
- Implement ChromaDB indexing.
- Implement dense retrieval.
- Implement basic generation.
- Record baseline metrics.

### Phase 5 — Chunking and Embedding Optimization

- Compare chunking strategies.
- Compare overlap configurations.
- Compare suitable embedding models.
- Record controlled experiment results.

### Phase 6 — Retrieval Optimization

- Implement BM25.
- Implement hybrid retrieval.
- Implement reciprocal rank fusion.
- Evaluate metadata filtering.
- Evaluate Top-K configurations.

### Phase 7 — Reranking Optimization

- Implement local Cross-Encoder reranking.
- Compare before-and-after ranking quality.
- Measure latency overhead.
- Conduct ablation studies.

### Phase 8 — Generation and Security Optimization

- Optimize grounded prompts.
- Implement citation validation.
- Implement conversational clarification.
- Implement professional response behaviours.
- Implement prompt injection mitigation.
- Implement API quota protection.

### Phase 9 — Failure Analysis and Final Evaluation

- Conduct root-cause analysis.
- Perform lightweight oracle context evaluation.
- Freeze the selected configuration.
- Execute held-out evaluation.
- Compare baseline and optimized results.
- Generate verified benchmark reports.

### Phase 10 — Backend Engineering and Validation

- Complete FastAPI endpoints.
- Implement caching and observability.
- Implement error handling.
- Complete automated tests.
- Validate security requirements.
- Verify backend readiness.

### Phase 11 — Frontend Development

- Begin only after explicit backend approval.
- Select frontend technology.
- Implement the approved user interface.
- Integrate backend APIs.
- Implement PDF source viewing.

### Phase 12 — Deployment and CD

- Verify free hosting feasibility.
- Configure deployment.
- Complete CI/CD integration.
- Perform production smoke tests.
- Document deployment limitations.

### Phase 13 — Portfolio and Interview Preparation

- Finalize README.
- Generate actual architecture diagrams.
- Generate benchmark charts.
- Prepare resume content.
- Prepare technical project explanations.
- Prepare interview questions and answers.

CI, testing, documentation and Git commits must continue throughout all applicable phases.

## 38. Milestone Approval Gates

Stop for manual approval at the following major milestones:

Milestone 1: Requirements and architecture completed.

Milestone 2: Knowledge base and evaluation dataset validated.

Milestone 3: Ingestion and baseline RAG validated.

Milestone 4: Retrieval and reranking experiments completed.

Milestone 5: Final evaluation and backend validated.

Milestone 6: Frontend completed and validated.

Milestone 7: Deployment verified.

Milestone 8: Portfolio deliverables completed.

Do not request approval for every minor coding operation within an authorized phase.

Do request approval before crossing a major milestone, introducing significant architectural changes, using new external services, performing destructive operations or expanding the project scope.

## 39. Milestone Completion Report

At every milestone, provide:

- Milestone name
- Objective
- Work completed
- Files created
- Files modified
- Important decisions
- Reasons for those decisions
- Commands executed
- Tests executed
- Actual test results
- Actual experiment results, where applicable
- API usage, where applicable
- Known issues
- Security considerations
- Git commit status
- Git push status
- Remaining tasks
- Recommended next phase

Clearly distinguish:

- Completed and verified
- Completed but not verified
- Pending
- Blocked
- Not applicable

Do not conceal failures or incomplete work.

## 40. Communication and Teaching Requirements

The project owner is building this project to develop practical GenAI engineering experience and prepare for technical interviews.

Explain important engineering decisions in clear and understandable language.

For each significant component, explain:

- What it does.
- Why it is required.
- How it works.
- Why the selected approach was chosen.
- What alternatives were considered.
- How it is evaluated.
- What its limitations are.

Do not overwhelm the project owner with unnecessary theoretical information during implementation.

Do not merely generate code without explaining important decisions.

Provide concise progress summaries and actionable next steps.

## 41. Explicitly Excluded Features

Do not implement the following unless the project owner explicitly approves a scope change:

- Paid APIs or infrastructure
- Complex employee authentication
- Employee registration system
- Employee management database
- Complex role-based access control
- Multi-agent architecture
- Agentic RAG
- LLM fine-tuning
- Kubernetes
- Unnecessary microservices
- Multiple vector databases
- Excessive LLM-based evaluation
- Unnecessary frontend development
- Fabricated benchmark results

## 42. Initial Authorized Task

You are currently authorized to execute only:

PHASE 0 — PROJECT INITIALIZATION, BUSINESS REQUIREMENTS AND SYSTEM ARCHITECTURE.

First inspect the current working directory, existing files, Git status, available Python version and relevant development environment.

Do not overwrite existing project files without inspection.

Prepare the initial project structure and professional planning documents.

Create the persistent AI development instructions and project state files.

Define the proposed architecture, business requirements, evaluation methodology, testing approach, security requirements, zero-budget strategy and milestone acceptance criteria.

Identify technical assumptions, dependencies, risks and unresolved decisions.

Do not generate the HR policy corpus yet.

Do not generate the evaluation dataset yet.

Do not implement document ingestion yet.

Do not download embedding or reranking models yet.

Do not call Groq or Gemini APIs.

Do not implement the RAG pipeline.

Do not implement the frontend.

Do not deploy anything.

Do not advance beyond Phase 0 without explicit approval.

After completing Phase 0, provide the milestone completion report and wait for the project owner's approval.

Begin by inspecting the current development environment and repository.

# Mandatory Phase Completion Reporting and Review Protocol

Update the existing `AGENTS.md` and `PROJECT_STATE.md` with the following permanent instructions. These instructions apply to all current and future development phases of PolicyLens.

## 1. Mandatory Reporting

After completing every authorized phase, implementation plan, experiment, or significant development task, generate a comprehensive completion report.

Do not simply state that the task is completed or ask whether to proceed to the next phase.

The project owner must be able to understand, independently review, and validate the work before approving further development.

## 2. Required Completion Report Format

Every completion report must contain the following sections:

### 1. Phase Overview
- Phase number and name.
- Objective of the current phase.
- Expected deliverables.
- Current completion status.

### 2. Work Completed
- What was implemented.
- What was configured.
- What was created or modified.
- Which requirements were satisfied.

### 3. Technical Implementation
- How the implementation works.
- Technologies, libraries and methods used.
- Why those technologies and approaches were selected.
- Important implementation details.
- Alternative approaches considered, where applicable.

### 4. Problems Encountered and Solutions

For every significant problem encountered, explain:

- Problem description.
- Root cause.
- Solution implemented.
- Reason for selecting that solution.
- Verification of the solution.
- Remaining limitations, if any.

If no problems were encountered, explicitly state that.

### 5. Files Created and Modified

List all relevant files created, modified or deleted.

For each file, briefly explain its purpose and the changes made.

### 6. Commands Executed

List significant commands executed during the phase, including:

- Environment setup commands.
- Dependency installation commands.
- Testing commands.
- Application execution commands.
- Git commands.

Do not include credentials or secret values.

### 7. Testing and Validation

Report:

- Tests performed.
- Total tests executed.
- Passed tests.
- Failed tests.
- Skipped tests.
- Validation results.
- Unverified functionality.
- Reasons for any failures or skipped tests.

Never claim that a test passed unless it was actually executed successfully.

### 8. Experiment and Performance Results

Where applicable, report:

- Experiment objective.
- Configuration used.
- Baseline results.
- Current results.
- Performance improvements or regressions.
- Observations.
- Conclusions.

Use actual measured results only.

If experimentation is not applicable to the current phase, explicitly state that.

### 9. Missing Features and Incomplete Work

Perform a self-review against:

- Original master project instructions.
- Current phase requirements.
- Acceptance criteria.
- Approved architecture.
- Security requirements.
- Zero-budget constraints.

Identify anything that is:

- Missing.
- Incomplete.
- Incorrect.
- Unverified.
- Deferred.
- Blocked.
- Inconsistent with previous decisions.

Do not conceal shortcomings.

### 10. Engineering Decisions and Justifications

Explain significant decisions made during the phase.

Clearly distinguish between:

- Previously approved decisions.
- New implementation decisions.
- Assumptions.
- Decisions requiring project owner approval.

### 11. Security, Budget and Resource Compliance

Confirm whether the implementation complies with:

- Strict zero-budget requirements.
- Lightweight Sentence Transformer model constraints.
- Virtual environment requirements.
- API quota restrictions.
- Secret management requirements.
- Security requirements.
- Resource consumption constraints.

Report any violations or potential risks.

### 12. Git and GitHub Status

Report:

- Current Git branch.
- Commit messages.
- Commit hashes.
- Push status.
- Uncommitted changes.
- GitHub Actions status, if applicable.

Do not claim that commits, pushes or CI workflows succeeded unless verified.

### 13. Recommendations and Improvements

Provide recommendations for:

- Correcting identified issues.
- Improving implementation quality.
- Reducing unnecessary complexity.
- Improving performance.
- Improving maintainability.
- Addressing technical debt.
- Completing missing requirements.

Classify recommendations as:

- Critical — must resolve before proceeding.
- Recommended — should resolve when practical.
- Optional — future enhancement.

Do not automatically implement recommendations outside the authorized scope.

### 14. Phase Acceptance Checklist

Provide a checklist containing every acceptance criterion and its corresponding status:

- Completed and verified.
- Completed but not verified.
- Partially completed.
- Pending.
- Blocked.
- Not applicable.

A phase must not be marked fully completed if mandatory acceptance criteria remain unsatisfied.

### 15. Next Phase Recommendation

Explain:

- Recommended next phase.
- Objective of the next phase.
- Required prerequisites.
- Dependencies.
- Potential risks.
- Whether the current phase is ready for approval.

Do not begin implementing the next phase.

## 3. Persistent Completion Reports

Create a dedicated directory:

`docs/phase_reports/`

Save every phase completion report as a Markdown file.

Use consistent filenames, such as:

- `PHASE_00_COMPLETION_REPORT.md`
- `PHASE_01_COMPLETION_REPORT.md`
- `PHASE_02_COMPLETION_REPORT.md`

For significant tasks within a phase, create appropriately named task reports when necessary.

Preserve previous reports and maintain revision history through Git.

Update `PROJECT_STATE.md`, `TASKS.md`, `DECISIONS.md`, `KNOWN_ISSUES.md` and other relevant documentation after completing each phase.

## 4. Mandatory Independent Review Gate

The project owner will share your completion report with an independent AI engineering reviewer for technical review.

The reviewer may identify missing requirements, architectural issues, implementation problems, security concerns or additional improvements.

Therefore:

- Stop after generating the completion report.
- Do not automatically proceed to the next phase.
- Do not assume that completing implementation constitutes approval.
- Wait for explicit project owner instructions.
- Address review findings before proceeding when instructed.
- Generate a revised completion report after implementing review corrections.

## 5. Mandatory Chat Response

In addition to saving the Markdown report in the repository, display the complete completion report directly in the Codex conversation.

Do not provide only a file path or a short completion message.

The report must be sufficiently self-contained for the project owner to copy and share with an independent reviewer without requiring access to the entire repository.

Include relevant code snippets, configurations, measured results and technical evidence where necessary, but do not expose secrets.

## 6. Reporting Integrity

Never fabricate implementation details, test results, benchmark metrics, Git commits or successful executions.

Clearly distinguish verified facts from assumptions and recommendations.

If execution is blocked or incomplete, generate a partial completion report describing the exact blocker and remaining work.

These reporting requirements are mandatory and must remain active throughout the entire PolicyLens development lifecycle.
