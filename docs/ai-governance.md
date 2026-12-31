# AI governance baseline

AIFlow is a development reference, not a certified production AI system.

| Risk | Existing control | Required follow-up |
|---|---|---|
| Unauthorized ingestion | Admin RBAC | Enterprise identity and tenant isolation |
| Prompt injection | Evidence treated as untrusted in RAG prompt | Adversarial evaluation and output validation |
| Hallucination | Evidence retrieval and source IDs | Human review and groundedness evaluation |
| Sensitive data | Local model option | Data classification, retention and deletion |
| Dependency vulnerabilities | CI audits and container scanning | Continuous remediation |
| Availability | HTTP metrics and health probes | SLOs, alerting and recovery exercises |

## Evaluation
The deterministic lexical retrieval regression suite measures recall@3 on four labeled queries and abstention on an unrelated query. This is not a benchmark of vector retrieval or model answer quality. Before production, evaluate representative documents, vector recall, citation correctness, groundedness, injection resistance and latency using real models.

Do not ingest confidential data into shared environments without authorization. Generated answers require human verification for consequential decisions.
