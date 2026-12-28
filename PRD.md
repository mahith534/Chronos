# Chronos --- Product Requirements & Technical Architecture Document

**Document type:** Product Requirements Document (PRD) + Technical
Overview\
**Project:** Chronos\
**Status:** Approved learning and implementation blueprint\
**Version:** 1.0\
**Last updated:** 23 December 2026

------------------------------------------------------------------------

## 1. Executive Summary

**Chronos is a general-purpose evolving knowledge intelligence engine.**

It is designed to help people and organizations maintain a reliable
understanding of information as facts change, sources disagree, new
evidence appears, and previously correct conclusions become outdated.

Most conventional document-search and Retrieval-Augmented Generation
(RAG) systems retrieve passages that are semantically similar to a
question. That is useful, but similarity alone does not establish
whether a statement is current, valid for a particular time or scope,
contradicted by stronger evidence, or superseded by a newer source.

Chronos treats **documents as evidence and claims as knowledge**.

It ingests information from multiple sources, extracts atomic claims,
tracks their provenance and temporal validity, connects related claims
and entities, detects potential changes and contradictions, investigates
uncertain cases, and produces answers supported by traceable evidence.
It should explicitly communicate uncertainty when the available evidence
is insufficient.

Chronos is also the principal hands-on learning project for developing
skills in LLM engineering, backend and data engineering, cloud
architecture, containerization, Kubernetes, Amazon EKS, and AWS
certification preparation.

------------------------------------------------------------------------

## 2. Problem Statement

Information changes over time. A source that was correct when published
may later become outdated, corrected, retracted, or contradicted.
Different sources may also describe different versions, jurisdictions,
populations, or conditions without actually disagreeing.

A conventional RAG system can retrieve an old but relevant passage and
use it to produce a confident, outdated answer. A vector similarity
score does not, by itself, establish truth, freshness, scope, or
temporal validity.

**Central problem:**

> How can an AI system maintain a reliable understanding of information
> when facts change, sources contradict each other, new evidence
> appears, and previously correct conclusions become outdated?

Chronos aims to address this by representing information as claims
connected to evidence, sources, entities, scopes, and time.

### 2.1 Illustrative use cases

-   A software library changes its supported Python versions, but an
    older document remains indexed.
-   A scientific paper is retracted or corrected after another system
    has already used it as evidence.
-   A public policy is amended, but an answer still reflects the
    previous version.
-   Two reports publish different statistics because they refer to
    different periods or populations.
-   A new report corrects a previously published figure.
-   Internal documentation conflicts with a newer official source.
-   A conclusion depends on another claim that has since changed.

These are examples of the types of situations Chronos should handle;
they are not claims that every such case can be automatically resolved.

------------------------------------------------------------------------

## 3. Product Vision

Build an evidence-driven system that can answer not only:

-   "What does the available information say?"

but also:

-   "What evidence supports this claim?"
-   "When was this claim valid?"
-   "When did Chronos learn about it?"
-   "Has the claim changed?"
-   "Does it conflict with another claim, or do the claims have
    different scopes?"
-   "Which conclusions may be affected by this new evidence?"
-   "How certain is the system, and what remains unresolved?"

### 3.1 Guiding principles

1.  **Evidence before assertion:** answers should be grounded in
    identifiable sources and claims.
2.  **Time matters:** publication time, discovery time, and real-world
    validity are distinct.
3.  **Scope matters:** differing statements are not necessarily
    contradictions.
4.  **Uncertainty is a valid result:** the system must be able to say
    that evidence is insufficient.
5.  **Human oversight:** uncertain or consequential decisions should be
    reviewable.
6.  **Reproducibility:** important outputs should be traceable to source
    versions, model versions, prompts, and evaluation results.
7.  **Measured complexity:** use a technology or agent only when it
    solves a demonstrated problem.
8.  **Architectural transparency:** every major technology choice must
    have a documented rationale and alternatives.

------------------------------------------------------------------------

## 4. Goals and Non-Goals

### 4.1 Goals

Chronos should:

-   Ingest documents and structured information from multiple sources.
-   Preserve source identity, provenance, publication dates, and
    document versions.
-   Extract atomic, structured factual claims.
-   Represent entities, relationships, scope, and temporal validity.
-   Distinguish real-world valid time from the time Chronos recorded
    information.
-   Retrieve relevant claims using semantic, keyword, metadata, and
    temporal filters.
-   Detect potential updates, supersession, and contradictions.
-   Investigate conflicts using available evidence.
-   Generate evidence-backed answers with traceable citations.
-   Express uncertainty and request human review when appropriate.
-   Identify claims and conclusions potentially affected by new
    evidence.
-   Provide evaluation datasets and repeatable measurements.
-   Run as a containerized application and support deployment to
    Kubernetes and Amazon EKS.

### 4.2 Non-goals for the initial release

Chronos will not initially:

-   Autonomously modify authoritative external records.
-   Automatically accept every extracted claim as true.
-   Guarantee detection of every contradiction or outdated statement.
-   Fact-check the entire public internet in real time.
-   Train a foundation model from scratch.
-   Make autonomous legal, medical, financial, or other high-impact
    decisions.
-   Operate as a fully autonomous multi-agent organization.
-   Require every component to run on AWS or Kubernetes from the first
    development milestone.

------------------------------------------------------------------------

## 5. Users and Primary Workflows

### 5.1 Intended users

-   Researchers tracking changing findings and evidence.
-   Developers and technical teams maintaining knowledge about APIs,
    libraries, and platforms.
-   Analysts working with versioned reports and statistics.
-   Organizations maintaining internal knowledge across changing
    documents and policies.
-   Developers and evaluators studying reliable RAG and agentic
    knowledge systems.

### 5.2 Core workflows

**Workflow A --- Add knowledge**

1.  A user supplies a document, URL, repository reference, or structured
    file.
2.  Chronos records source metadata and ingests the content.
3.  The document is parsed, normalized, and versioned.
4.  Candidate claims are extracted and validated.
5.  Claims are linked to their source evidence and relevant entities.
6.  The new information becomes searchable and available for further
    analysis, subject to validation rules.

**Workflow B --- Ask an evidence-backed question**

1.  A user asks a question, optionally with a time or scope constraint.
2.  Chronos identifies relevant entities, claims, and temporal
    requirements.
3.  It retrieves candidate evidence using semantic, keyword, and
    metadata-based methods.
4.  It checks claim status, scope, dates, and known conflicts.
5.  It constructs an evidence-grounded response.
6.  It provides citations, dates, and uncertainty where appropriate.

**Workflow C --- Investigate a change or conflict**

1.  Chronos detects a new or changed candidate claim.
2.  It finds related existing claims and their evidence.
3.  It compares subject, predicate, object, scope, and time.
4.  It classifies the relationship: update, contradiction, scope
    difference, compatible statement, or unresolved.
5.  It gathers corroborating or conflicting evidence where useful.
6.  It produces an investigation report.
7.  A human can review and record a decision when required.

**Workflow D --- Assess impact**

1.  A claim is updated, challenged, or marked as superseded.
2.  Chronos finds related claims and conclusions that depend on it.
3.  It estimates which stored conclusions may need re-evaluation.
4.  It reports the evidence and dependency path.
5.  A user reviews the impact report.

------------------------------------------------------------------------

## 6. Functional Requirements

  -----------------------------------------------------------------------
  ID                      Requirement             Priority
  ----------------------- ----------------------- -----------------------
  FR-01                   Ingest PDF, text, HTML, Must
                          web content, GitHub     
                          material, CSV, and JSON 

  FR-02                   Preserve source         Must
                          metadata, document      
                          versions, and           
                          provenance              

  FR-03                   Extract atomic claims   Must
                          into a validated        
                          structured schema       

  FR-04                   Associate claims with   Must
                          supporting source       
                          passages                

  FR-05                   Track valid time and    Must
                          Chronos                 
                          observation/recording   
                          time separately         

  FR-06                   Support semantic and    Must
                          keyword-based claim     
                          retrieval               

  FR-07                   Filter and rank         Must
                          evidence by scope,      
                          version, and time       

  FR-08                   Identify candidate      Must
                          updates and             
                          contradictions          

  FR-09                   Distinguish             Must
                          contradictions from     
                          scope or time           
                          differences             

  FR-10                   Generate answers with   Must
                          evidence references     

  FR-11                   Communicate             Must
                          insufficient evidence   
                          and unresolved          
                          conflicts               

  FR-12                   Maintain relationships  Should
                          between entities and    
                          claims                  

  FR-13                   Produce impact reports  Should
                          for changed claims      

  FR-14                   Support human review    Should
                          and recorded decisions  

  FR-15                   Expose application      Should
                          capabilities through an 
                          API and user interface  

  FR-16                   Record traces, errors,  Must
                          model versions, and     
                          evaluation results      

  FR-17                   Support containerized   Should
                          deployment and          
                          Kubernetes              
                          orchestration           

  FR-18                   Support an AWS          Should
                          deployment using Amazon 
                          EKS                     

  FR-19                   Expose Chronos to AI    Should
                          applications through an 
                          MCP server              
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 7. Knowledge and Temporal Model

The central data model is claim-oriented. Documents are retained as
evidence; they are not treated as indivisible units of knowledge.

### 7.1 Core entities

-   **Source:** origin of information, such as a website, repository,
    paper, or organization.
-   **Document:** a logical source document.
-   **DocumentVersion:** a specific version or captured revision of a
    document.
-   **Claim:** an atomic statement extracted from evidence.
-   **Evidence:** the passage or structured data supporting or
    challenging a claim.
-   **Entity:** a person, organization, product, technology, location,
    or other identifiable subject.
-   **Relationship:** a typed link between entities or claims.
-   **Conflict:** a recorded potential disagreement or incompatibility
    between claims.
-   **Investigation:** a process and report for examining a change or
    conflict.
-   **Decision:** a human-reviewed outcome, including reviewer and
    decision history.

### 7.2 Example claim record

The following is illustrative schema data, not a real-world assertion:

``` json
{
  "claim_id": "C-001",
  "subject": "Library X",
  "predicate": "supports_python_version",
  "object": "3.10",
  "source_id": "SRC-001",
  "document_version": "2.0",
  "valid_from": "2025-01-01",
  "valid_to": null,
  "observed_at": "2025-01-15",
  "confidence": 0.92,
  "status": "unverified",
  "scope": {
    "library_version": "2.0"
  }
}
```

The example values are placeholders. Confidence is an estimate produced
by a defined process, not proof that a claim is true.

### 7.3 Bitemporal knowledge

Chronos must distinguish at least two time dimensions:

-   **Valid time:** when the information is considered true in the real
    world.
-   **Transaction/observation time:** when Chronos learned, recorded, or
    changed its representation of the information.

Publication time should also be retained as source metadata. It must not
automatically be treated as the effective date.

Example: a policy amendment may take effect in July but be published in
September. Chronos should preserve both the effective date and the date
the system learned about it. This enables questions such as:

-   "What did Chronos know in August?"
-   "Based on what we know now, what policy was valid in August?"

The exact schema and handling of open-ended intervals, corrections, and
time zones will be specified during implementation.

### 7.4 Claim relationships

Candidate relationship types include:

-   supports
-   contradicts
-   supersedes
-   updates
-   narrows_scope_of
-   broadens_scope_of
-   depends_on
-   derived_from
-   corroborates

Relationships must include provenance and, where relevant, temporal and
scope information.

------------------------------------------------------------------------

## 8. System Architecture

Chronos is organized into logical layers. These are architectural
boundaries, not a requirement to create a separate microservice for
every layer.

### 8.1 Logical layers

1.  **Source ingestion**
    -   Accept documents, web pages, repository content, and structured
        data.
    -   Capture source metadata and versions.
    -   Initial tools: Python, PyMuPDF, BeautifulSoup, source APIs.
2.  **Document processing**
    -   Parse, clean, normalize, segment, and identify document
        structure.
    -   Preserve source offsets or other references needed to locate
        evidence.
3.  **Knowledge extraction**
    -   Extract entities and atomic claims.
    -   Normalize claim fields.
    -   Validate structured output.
    -   Initial tools: Hugging Face Transformers, local LLMs, Pydantic.
4.  **Knowledge storage**
    -   Store sources, claims, dates, decisions, and metadata.
    -   Store embeddings for semantic retrieval.
    -   Store graph relationships where graph traversal is useful.
5.  **Knowledge reasoning**
    -   Match related claims.
    -   Apply temporal and scope reasoning.
    -   Detect candidate updates and contradictions.
    -   Track dependencies and potential impact.
    -   Use deterministic code for explicit rules and models for
        language interpretation.
6.  **Retrieval and generation**
    -   Understand query intent and temporal scope.
    -   Retrieve and rank evidence.
    -   Construct grounded context.
    -   Generate an answer and validate its evidence references.
7.  **Investigation orchestration**
    -   Coordinate retrieval, extraction, verification, and impact
        analysis.
    -   Manage workflow state, retries, checkpoints, and human review.
8.  **Evaluation, security, and operations**
    -   Evaluate extraction, retrieval, temporal accuracy, contradiction
        detection, and answer quality.
    -   Protect ingestion and tool execution.
    -   Record traces, metrics, audit events, and errors.
9.  **API, interface, and deployment**
    -   Expose application functionality through an API and UI.
    -   Package components as containers.
    -   Deploy locally first, then to Kubernetes and Amazon EKS.

### 8.2 High-level data flow

``` text
External Sources
      |
      v
Ingestion and Version Capture
      |
      v
Document Parsing and Normalization
      |
      v
Claim and Entity Extraction
      |
      v
Schema Validation and Evidence Linking
      |
      v
Knowledge Storage
  |       |        |
  v       v        v
SQL     Vector    Graph
Data    Search    Relations
  \       |        /
   \      |       /
    v     v      v
 Temporal and Evidence Reasoning
               |
               v
      Investigation Workflow
               |
               v
       Evidence Verification
               |
       +-------+--------+
       |                |
       v                v
 Answer and          Change / Impact
 Citation            Report
       |                |
       +-------+--------+
               |
               v
        User Interface
               |
               v
       Evaluation and Audit
```

------------------------------------------------------------------------

## 9. Technology Stack

The stack is a proposed baseline, not a collection of technologies that
must all be introduced immediately. Each choice must be validated
against project requirements and documented in an Architecture Decision
Record (ADR).

### 9.1 Languages and application foundation

  ------------------------------------------------------------------------
  Technology        Intended use      Why it is a        Alternatives to
                                      candidate          evaluate
  ----------------- ----------------- ------------------ -----------------
  Python            Main application, Strong AI/ML       TypeScript, Java,
                    ingestion, ML,    ecosystem, rapid   Go
                    evaluation, APIs  experimentation,   
                                      broad library      
                                      support            

  SQL               Relational data   Essential for      NoSQL query
                    access and        relational storage models
                    analysis          and querying       

  Bash / shell      Development and   Common tooling for PowerShell and
                    deployment        Linux, containers, task runners
                    automation        and CI             
  ------------------------------------------------------------------------

**Initial direction:** Python is the primary implementation language
because Chronos is heavily centered on data processing, ML, and LLM
workflows. This is not a claim that Python is best for every service.
Performance-sensitive or infrastructure-specific components can be
reconsidered if evidence justifies another language.

### 9.2 AI, ML, and model tooling

  -----------------------------------------------------------------------
  Technology              Intended use            Alternatives to
                                                  evaluate
  ----------------------- ----------------------- -----------------------
  PyTorch                 Neural network and      TensorFlow, JAX
                          model experiments       

  Hugging Face Tokenizers Tokenization            tiktoken, SentencePiece
                          experiments and         
                          model-compatible        
                          tokenization            

  Hugging Face            Pretrained model        Model-provider SDKs,
  Transformers            loading and inference   llama.cpp-based
                                                  runtimes

  Sentence Transformers   Sentence embeddings and Other embedding models
                          semantic similarity     and APIs

  Ollama                  Convenient local model  llama.cpp, vLLM, hosted
                          execution during        model APIs
                          development             

  Pydantic                Validated structured    Dataclasses, attrs,
                          data and model outputs  JSON Schema validators
  -----------------------------------------------------------------------

**Initial direction:** prefer local/open models and open-source tools
for learning and early development. Model selection will be based on
task quality, hardware requirements, latency, licensing,
structured-output reliability, and reproducibility. A local model is not
automatically cheaper or better for every workload.

### 9.3 Retrieval and data stores

  -----------------------------------------------------------------------
  Technology        Intended use      Why it is a       Alternatives to
                                      candidate         evaluate
  ----------------- ----------------- ----------------- -----------------
  PostgreSQL        Sources, claims,  Transactions,     SQLite, MongoDB,
                    evidence          relational        DynamoDB
                    metadata,         integrity, mature 
                    temporal records, SQL, JSONB        
                    users, decisions                    

  Qdrant            Persistent vector Purpose-built     FAISS, Chroma,
                    retrieval         vector search,    pgvector,
                                      metadata          OpenSearch
                                      filtering,        
                                      open-source       
                                      deployment        
                                      options           

  Neo4j Community   Entity and claim  Graph model and   PostgreSQL
                    relationship      traversal         recursive
                    exploration       capabilities      queries, RDF
                                                        stores, other
                                                        graph databases

  S3                Durable object    Managed object    Local filesystem,
                    storage for       storage and       other object
                    source files and  integration with  stores
                    artifacts in AWS  AWS services      

  Redis             Optional caching  Low-latency data  In-process cache,
                    and coordination  structures and    database-backed
                                      common            coordination
                                      queue/cache       
                                      integrations      
  -----------------------------------------------------------------------

**Initial direction:** PostgreSQL is the authoritative store for
structured records. Qdrant is the initial candidate for vector
retrieval. Neo4j is introduced only when graph traversal or relationship
exploration demonstrates value. We will avoid maintaining multiple
stores without a clear ownership and synchronization model.

For early experiments, FAISS or a simpler local store may be enough. The
decision to adopt Qdrant should follow a comparison of persistence,
filtering, operational complexity, and retrieval needs.

### 9.4 LLM application frameworks and orchestration

  -----------------------------------------------------------------------
  Technology              Intended use            Alternatives to
                                                  evaluate
  ----------------------- ----------------------- -----------------------
  LangChain               Model, prompt,          Direct SDKs and custom
                          retriever, and tool     Python
                          integrations            

  LangGraph               Stateful investigation  Explicit Python state
                          workflows, branching,   machines, other
                          retries, checkpoints,   workflow engines
                          human review            

  RAGAS                   RAG evaluation          Custom evaluation suite
                          experiments             and human review

  Arize Phoenix           Tracing and evaluation  LangSmith,
                          visibility              OpenTelemetry-based
                                                  tooling
  -----------------------------------------------------------------------

**Initial direction:** understand and implement core retrieval and
workflow concepts in plain Python before adopting abstractions.
LangChain and LangGraph should reduce meaningful integration or
orchestration complexity, not hide concepts the project needs to
understand.

A multi-agent design is not a starting requirement. Begin with a
controlled workflow and introduce separate agents only if measurable
benefits justify the extra latency, cost, and failure modes.

### 9.5 Backend and frontend

  -----------------------------------------------------------------------
  Technology              Intended use            Alternatives to
                                                  evaluate
  ----------------------- ----------------------- -----------------------
  FastAPI                 HTTP API and service    Flask, Django, Litestar
                          endpoints               

  Streamlit               Early internal UI and   Gradio, React frontend
                          experiments             

  React (optional later)  More customized         Streamlit, other
                          production UI           frontend frameworks
  -----------------------------------------------------------------------

**Initial direction:** FastAPI for the API and Streamlit for a quick
first interface. A separate frontend framework can be considered if user
experience or product requirements outgrow the initial UI.

### 9.6 Containers and orchestration

  -----------------------------------------------------------------------
  Technology              Intended use            Alternatives to
                                                  evaluate
  ----------------------- ----------------------- -----------------------
  Docker                  Build and run           Podman, other
                          application containers  OCI-compatible tooling

  Docker Compose          Local multi-container   Local Kubernetes,
                          development             manually run processes

  Kubernetes              Container orchestration ECS, Nomad, Docker
                          and workload management Compose for smaller
                                                  deployments

  kind or Minikube        Local Kubernetes        Other local Kubernetes
                          learning and testing    distributions

  Helm                    Package and configure   Kustomize, plain
                          Kubernetes deployments  manifests

  Amazon EKS              Managed Kubernetes on   Amazon ECS,
                          AWS                     self-managed Kubernetes
  -----------------------------------------------------------------------

**Initial direction:** use Docker and Compose for repeatable local
development, then deploy to a local Kubernetes cluster before moving to
EKS. EKS is included both as a project deployment target and as a
learning objective. It is not assumed to be necessary for every
production workload.

Kubernetes topics to cover include:

-   Pods, Deployments, ReplicaSets, and Services
-   Namespaces, labels, selectors, and configuration
-   ConfigMaps and Secrets
-   Ingress and load balancing
-   Readiness, liveness, and startup probes
-   Resource requests and limits
-   Jobs and CronJobs
-   Persistent Volumes and Persistent Volume Claims
-   RBAC and service accounts
-   Networking and DNS
-   Rolling updates and rollbacks
-   Horizontal Pod Autoscaler
-   Helm and Kustomize
-   Logging, metrics, and troubleshooting

For EKS, additionally study:

-   Cluster architecture and managed control plane
-   Worker nodes and node groups
-   EC2-backed nodes versus Fargate profiles
-   IAM integration and workload identity
-   VPC, subnets, security groups, and load balancers
-   ECR image storage
-   Cluster upgrades and add-ons
-   Monitoring, logging, security, and cost management

### 9.7 AWS services

  -----------------------------------------------------------------------
  AWS service             Intended use in Chronos Relevant learning
  ----------------------- ----------------------- -----------------------
  IAM                     Identity and access     Users, roles, policies,
                          control                 least privilege

  VPC                     Network boundaries and  Subnets, route tables,
                          connectivity            security groups

  S3                      Source documents and    Buckets, policies,
                          artifacts               encryption, lifecycle

  ECR                     Container image         Image publishing and
                          registry                scanning concepts

  EKS                     Kubernetes control      Cluster and workload
                          plane and cluster       operations
                          integration             

  EC2                     Compute and Kubernetes  Instances, pricing,
                          worker capacity         scaling

  ELB / ALB               External traffic        Load balancing and
                          routing                 ingress integration

  RDS                     Managed PostgreSQL      Backups, availability,
                          option                  connectivity

  CloudWatch              Logs, metrics, alarms   Observability and
                                                  operational monitoring

  CloudTrail              AWS API activity        Auditing and governance
                          history                 

  Lambda                  Optional event-driven   Serverless compute
                          tasks                   

  API Gateway             Optional API entry      Managed API exposure
                          point                   

  Bedrock                 Optional managed        Model access,
                          foundation-model access guardrails, pricing

  SageMaker AI            Optional ML development Managed ML workflows
                          and deployment          

  OpenSearch              Optional search and     Full-text and hybrid
                          analytics               search
  -----------------------------------------------------------------------

AWS services will be introduced when there is a clear learning or
architectural reason. The initial project should not depend on paid
managed AI services.

### 9.8 Model Context Protocol (MCP)

MCP is an open standard that lets AI applications call external tools.
Chronos provides an MCP server so that a connected application's model
can read documents and propose claims, while Chronos checks them. The
server is a thin layer over the same code used by the rest of the
project. See `docs/decisions/ADR-013-mcp-server.md`.

------------------------------------------------------------------------

## 10. Architectural Decision Process

A core project requirement is that **every meaningful architectural
decision must be understood, justified, and documented**.

We will not choose a language, framework, database, model, or cloud
service merely because it is popular or appears in a tutorial.

### 10.1 Decision checklist

For each significant decision, document:

1.  **Context:** What problem are we solving?
2.  **Requirements:** What functional and non-functional requirements
    matter?
3.  **Constraints:** Budget, skills, hardware, deployment environment,
    licensing, and operational capacity.
4.  **Candidates:** Which realistic alternatives could solve the
    problem?
5.  **Comparison:** How do the candidates differ for this specific
    workload?
6.  **Decision:** What are we choosing?
7.  **Rationale:** Why is this the best current fit?
8.  **Advantages:** What benefits do we gain?
9.  **Disadvantages:** What complexity, limitations, and risks do we
    accept?
10. **Consequences:** What does this choice make easier or harder later?
11. **Revisit conditions:** What evidence or changed requirement would
    justify changing the decision?

### 10.2 Architecture Decision Records

Store ADRs in:

``` text
docs/
└── decisions/
    ├── ADR-001-language-choice.md
    ├── ADR-002-backend-framework.md
    ├── ADR-003-relational-database.md
    ├── ADR-004-vector-search.md
    ├── ADR-005-embedding-model.md
    ├── ADR-006-graph-storage.md
    ├── ADR-007-rag-framework.md
    ├── ADR-008-agent-orchestration.md
    ├── ADR-009-containerization.md
    ├── ADR-010-local-orchestration.md
    ├── ADR-011-kubernetes-vs-ecs.md
    ├── ADR-012-aws-deployment.md
    └── ADR-013-mcp-server.md
```

The list is a starting point; ADRs should be added as decisions arise.
An ADR records the reasoning at the time of the decision. It should not
be silently rewritten when the architecture changes; a later ADR can
supersede it.

### 10.3 Required comparison dimensions

Depending on the decision, compare:

-   Functional fit
-   Performance and latency
-   Scalability
-   Reliability and consistency
-   Developer experience
-   Ecosystem and community
-   Security
-   Portability and vendor lock-in
-   Operational complexity
-   Cost, including hidden operational cost
-   Learning value
-   Licensing and model/data restrictions

### 10.4 Experiments before commitment

Where practical, build small comparative experiments. Examples:

-   FAISS versus Qdrant versus pgvector.
-   Dense retrieval versus keyword retrieval versus hybrid retrieval.
-   Local model alternatives for claim extraction.
-   Direct Python workflow versus LangChain/LangGraph.
-   Docker Compose versus Kubernetes for local deployment.
-   EKS versus ECS for the target deployment.

The chosen option should be supported by requirements and evidence, not
by a predetermined conclusion.

------------------------------------------------------------------------

## 11. Data Sources and Datasets

Chronos needs both realistic documents and controlled evaluation data.

### 11.1 Initial source domains

**Technology** - Python documentation: https://docs.python.org/3/ - AWS
documentation: https://docs.aws.amazon.com/ - GitHub repositories,
release notes, changelogs, and deprecation notices: https://github.com/

**Science** - arXiv: https://arxiv.org/ - PubMed:
https://pubmed.ncbi.nlm.nih.gov/

**Policies and public information** - Official government publications,
regulatory notices, amendments, and versioned reports. - Preserve
original source identity and distinguish publication date from effective
date.

**Business and statistics** - Public annual reports, time-dependent
statistics, and versioned reports from identifiable publishers.

Use sources in accordance with their terms, licenses, access policies,
and applicable law. Preserve source URLs and retrieval metadata. Avoid
treating a search snippet as a substitute for the original evidence.

### 11.2 Controlled temporal benchmark

Create an initial benchmark of approximately 300--500 scenarios. Each
scenario should include:

-   Original and updated source material.
-   Ground-truth claims.
-   Relevant dates and scopes.
-   Expected claim relationships.
-   Expected system behaviour.
-   Human-reviewed labels.

Scenario types should include:

-   Updated claim.
-   Direct contradiction.
-   Partial contradiction.
-   Different scope or version.
-   Historical validity.
-   Delayed discovery.
-   Retraction or correction.
-   Incomplete evidence.
-   Dependency change.
-   Compatible statements that appear different.

Split the data into development, validation, and held-out test sets. Do
not tune repeatedly against the held-out test set.

LLM-generated scenarios may help with development, but they should not
be the sole source of evaluation ground truth.

------------------------------------------------------------------------

## 12. Evaluation Strategy

Chronos must be evaluated against simpler baselines to test whether its
additional complexity provides measurable value.

### 12.1 Systems to compare

1.  **Traditional RAG:** document chunking, embedding retrieval, and
    answer generation.
2.  **Temporal RAG:** RAG with date, version, and metadata-aware
    filtering.
3.  **Chronos:** claim-level representation, provenance, temporal
    reasoning, contradiction analysis, and investigation workflows.

All systems should use the same source collections and test questions
where possible.

### 12.2 Metrics

  Area                      Metrics
  ------------------------- --------------------------------------------------
  Claim extraction          Precision, recall, F1
  Entity extraction         Precision, recall, F1
  Retrieval                 Recall@K, MRR, nDCG
  Temporal reasoning        Temporal classification accuracy
  Contradiction detection   Precision, recall, F1
  Evidence quality          Evidence coverage and citation precision
  Answer quality            Faithfulness, relevance, unsupported-answer rate
  Impact analysis           Impact precision and recall
  Agent workflows           Task completion, tool error rate, retries
  Security                  Attack success rate on defined test cases
  Operations                Latency, throughput, availability, resource use
  Cost                      Model inference and infrastructure cost

### 12.3 Provisional project targets

These are goals to test, not achieved results or guarantees:

-   Claim extraction F1: at least 85%.
-   Temporal classification accuracy: at least 90%.
-   Contradiction detection F1: at least 80%.
-   Citation precision: at least 95%.
-   Impact analysis recall: at least 80%.
-   Unsupported-answer rate: at most 5% on predefined
    insufficient-evidence questions.

Targets may be revised after a baseline is measured and the benchmark is
validated.

### 12.4 Evaluation controls

-   Use human-reviewed ground truth.
-   Keep a held-out test set.
-   Record model, prompt, and code versions.
-   Repeat runs when model variability matters.
-   Separate extraction, retrieval, reasoning, and generation errors.
-   Report uncertainty or confidence intervals where appropriate.
-   Track latency and cost alongside quality.
-   Do not rely solely on an LLM-as-judge for high-stakes evaluation.

------------------------------------------------------------------------

## 13. Security, Safety, and Governance

Chronos processes external documents and may call tools. Both create
security risks.

Initial security requirements:

-   Treat ingested documents and retrieved text as untrusted data.
-   Test for direct and indirect prompt injection.
-   Do not allow document text to grant itself tool permissions.
-   Validate model outputs against schemas.
-   Apply least-privilege access to tools, services, and AWS resources.
-   Separate authentication from authorization.
-   Protect credentials and sensitive configuration.
-   Maintain audit records for investigations and human decisions.
-   Limit tool permissions and validate arguments.
-   Use human approval for consequential or uncertain decisions.
-   Define retention and deletion policies for ingested data.
-   Avoid exposing private or restricted source material in generated
    answers.

Security testing should include malicious documents, poisoned evidence,
unauthorized tool requests, data leakage attempts, and incorrect
citation scenarios.

Chronos is an information-support system, not an autonomous authority.
Users remain responsible for consequential decisions.

------------------------------------------------------------------------

## 14. Deployment and Operations Strategy

Deployment should evolve in stages. Do not begin with a distributed
production architecture before the core knowledge model and retrieval
pipeline work.

### Stage 1 --- Local development

-   Python virtual environment and project tooling.
-   Local models through Ollama or another suitable runtime.
-   Local PostgreSQL, Qdrant, and other dependencies as needed.
-   Unit and integration tests.
-   Streamlit interface and FastAPI API.

### Stage 2 --- Containerized local application

-   Dockerfiles for application components.
-   Docker Compose for local multi-container development.
-   Environment-based configuration.
-   Health checks and structured logs.
-   Repeatable startup and teardown.

### Stage 3 --- Local Kubernetes

-   Create a local cluster using kind or Minikube.
-   Deploy API and worker workloads.
-   Configure Services, ConfigMaps, Secrets, probes, resource requests,
    and limits.
-   Add Jobs and CronJobs where useful.
-   Package deployments with Helm or Kustomize.
-   Test rolling updates, failure recovery, and autoscaling.

### Stage 4 --- AWS foundations

-   Establish IAM and VPC design.
-   Store images in ECR.
-   Store documents and artifacts in S3.
-   Evaluate RDS for managed PostgreSQL.
-   Set up CloudWatch logging and metrics.
-   Configure budgets, billing alerts, and resource cleanup procedures.

### Stage 5 --- Amazon EKS

-   Create and configure an EKS cluster.
-   Deploy Chronos workloads.
-   Integrate networking and load balancing.
-   Configure workload identity and least-privilege access.
-   Evaluate EC2 node groups versus Fargate for appropriate workloads.
-   Configure autoscaling, monitoring, logging, upgrades, and security.
-   Document operational runbooks and teardown procedures.

### 14.1 Conceptual target deployment

``` text
Users
  |
  v
Load Balancer / Ingress
  |
  v
Amazon EKS Cluster
  |
  +-- API Deployment (FastAPI)
  |
  +-- Ingestion Worker Deployment
  |
  +-- Investigation Workflow Workers
  |
  +-- Evaluation Jobs / CronJobs
  |
  +-- Supporting application workloads
  |
  +------ AWS managed or separately operated data services
          |
          +-- RDS PostgreSQL
          +-- S3
          +-- Optional cache / vector / graph services
```

This is a conceptual target. The final topology depends on measured
needs, availability requirements, cost, and operational complexity.
Stateful databases do not have to run inside Kubernetes; managed
services may be more appropriate.

### 14.2 Cost controls

AWS and EKS can create charges even during experimentation. Before
creating resources:

-   Review current AWS pricing and free-tier eligibility.
-   Set a budget and billing alerts.
-   Understand EKS cluster, compute, storage, load balancer, networking,
    and data-transfer costs.
-   Use small, temporary environments.
-   Avoid leaving idle clusters and load balancers running.
-   Delete experimental resources when finished.
-   Keep local development as the default for routine learning.

Never assume a service is free because the application code or tool is
open source.

------------------------------------------------------------------------

## 15. Learning and Implementation Roadmap

**Planned effort:** approximately 20--25 hours per week.\
**Indicative duration:** 16 weeks for the core learning sequence, with
deployment and polish extended if needed.\
**Estimated effort:** approximately 350--400 hours.

The roadmap is a learning plan, not a promise that a production-grade
system will be complete in 16 weeks.

  -----------------------------------------------------------------------
  Week                    Main learning           Chronos deliverable
  ----------------------- ----------------------- -----------------------
  1                       Tokenization, NLP       Tokenization Explorer
                          basics, BPE, WordPiece, 
                          SentencePiece, token    
                          IDs, context windows    

  2                       Embeddings, similarity, Semantic claim search
                          dense and sparse        prototype
                          representations         

  3--4                    Neural networks,        Transformer experiments
                          PyTorch, Transformers,  
                          attention, inference    

  5                       Prompting, structured   Structured claim
                          output, model APIs and  extraction
                          local inference         

  6--7                    RAG, chunking,          Evidence-aware
                          retrieval, metadata,    retrieval
                          hybrid search,          
                          reranking               

  8                       Vector indexes and      Persistent semantic
                          databases, FAISS,       retrieval
                          Qdrant, pgvector        

  9                       LangChain concepts,     Reusable
                          pipelines, parsers,     extraction/retrieval
                          tracing                 pipeline

  10                      Tool calling, workflow  Investigation workflow
                          state, LangGraph,       
                          checkpoints, human      
                          review                  

  11                      Knowledge graphs,       Claim graph and
                          temporal reasoning,     conflict detection
                          advanced RAG,           
                          contradiction detection 

  12                      Fine-tuning, SFT,       Small model experiment
                          LoRA/QLoRA, PEFT,       
                          quantization            

  13                      Evaluation, RAGAS,      Temporal benchmark and
                          custom metrics,         baseline comparison
                          tracing, human          
                          evaluation              

  14                      Prompt injection, data  Secure ingestion and
                          security, guardrails,   tool execution
                          identity, access        
                          control                 

  15                      FastAPI, Docker,        Containerized app and
                          Compose, Kubernetes     local Kubernetes
                          fundamentals, Helm,     deployment
                          observability           

  16                      AWS architecture, IAM,  Initial AWS/EKS
                          VPC, S3, ECR, EKS, RDS, deployment and
                          CloudWatch, cost        architecture
                          controls                documentation
  -----------------------------------------------------------------------

Some subjects require continued study after the 16-week sequence. In
particular, Kubernetes and AWS operations should be practiced beyond a
first successful deployment.

### 15.1 Weekly time allocation

A suggested 24-hour week:

-   Conceptual learning: 5 hours.
-   Experiments and comparisons: 8 hours.
-   Chronos implementation: 6 hours.
-   AWS certification preparation: 3 hours.
-   Evaluation and engineering journal: 2 hours.

Adjust the allocation based on difficulty and project progress.

------------------------------------------------------------------------

## 16. AWS Certification Alignment

Chronos will provide practical context for AWS learning, but project
work alone does not cover every exam objective.

### 16.1 AWS Certified Cloud Practitioner (CLF-C02)

Study the current official exam guide and cover:

-   Cloud concepts.
-   Security and compliance.
-   Core AWS services and technology.
-   Billing, pricing, and support.

Official exam guide:\
https://docs.aws.amazon.com/aws-certification/latest/examguides/cloud-practitioner-02.html

### 16.2 AWS Certified AI Practitioner (AIF-C01)

Study the current official exam guide and cover:

-   AI and ML fundamentals.
-   Generative AI fundamentals.
-   Foundation model applications.
-   Responsible AI.
-   Security, compliance, and governance for AI solutions.

Official exam guide:\
https://docs.aws.amazon.com/aws-certification/latest/examguides/ai-practitioner-01.html

AWS Skill Builder:\
https://skillbuilder.aws/

Exam domain weights and objectives can change. Verify the current
official guides before scheduling an exam. Schedule based on
practice-exam readiness, not simply because the project roadmap has
reached a particular week.

------------------------------------------------------------------------

## 17. Repository Structure

The repository should grow incrementally. Do not create empty packages
or services just to match the final diagram.

``` text
chronos/
├── experiments/
│   ├── tokenization/
│   ├── embeddings/
│   ├── transformers/
│   └── fine_tuning/
├── src/
│   ├── ingestion/
│   ├── preprocessing/
│   ├── extraction/
│   ├── claims/
│   ├── temporal/
│   ├── retrieval/
│   ├── reasoning/
│   ├── graph/
│   ├── investigation/
│   ├── agents/
│   ├── evaluation/
│   └── security/
├── workflows/
│   ├── langchain/
│   └── langgraph/
├── datasets/
│   ├── raw/
│   ├── processed/
│   └── benchmarks/
├── api/
├── frontend/
├── tests/
├── infrastructure/
│   ├── docker/
│   ├── kubernetes/
│   └── aws/
├── docs/
│   ├── architecture/
│   ├── decisions/
│   ├── experiments/
│   └── operations/
├── docker-compose.yml
├── pyproject.toml
└── README.md
```

Data files, credentials, model weights, and private source material
should not be committed unless the repository policy and applicable
licenses explicitly permit it.

------------------------------------------------------------------------

## 18. Milestones and Definition of Done

  -----------------------------------------------------------------------
  \#                      Milestone               Completion evidence
  ----------------------- ----------------------- -----------------------
  1                       Tokenization Explorer   Reproducible
                                                  experiments and
                                                  explanations of
                                                  tokenization behaviour

  2                       Embedding and semantic  Search prototype with
                          search                  measured retrieval
                                                  behaviour

  3                       Transformer experiments Working
                                                  pretrained-model
                                                  experiments and
                                                  documented findings

  4                       Structured claim        Validated claim schema
                          extraction              with source evidence

  5                       Temporal knowledge      Valid time and
                          model                   observation time
                                                  represented and tested

  6                       RAG retrieval           Evidence-grounded
                                                  retrieval with metadata
                                                  and temporal filters

  7                       Persistent storage      Data survives restarts
                                                  and integrity tests
                                                  pass

  8                       Reusable pipelines      Extraction and
                                                  retrieval workflows are
                                                  tested and traced

  9                       Investigation workflow  Stateful workflow
                                                  supports retries and
                                                  review

  10                      Knowledge graph and     Relationship model and
                          contradiction detection labelled evaluation
                                                  cases

  11                      Fine-tuning experiment  Prompting baseline
                                                  compared with a
                                                  fine-tuned candidate

  12                      Evaluation suite        Held-out benchmark and
                                                  baseline comparison

  13                      Security controls       Defined attack tests
                                                  and documented
                                                  mitigations

  14                      Containerized           Repeatable Docker
                          application             deployment and CI
                                                  checks

  15                      Kubernetes and EKS      Local Kubernetes
                          deployment              deployment and
                                                  documented EKS
                                                  deployment

  16                      Project documentation   Architecture, ADRs,
                          and certification       runbooks, evaluation
                          readiness               report, and exam
                                                  practice
  -----------------------------------------------------------------------

A milestone is not complete merely because a demo works once. It should
have tests, reproducible instructions, documented limitations, and an
explanation of the design decisions involved.

------------------------------------------------------------------------

## 19. Engineering Practices

1.  **First principles before frameworks:** understand the underlying
    mechanism before adopting an abstraction.
2.  **Build incrementally:** introduce one new concept or component at a
    time.
3.  **Measure before optimizing:** establish a baseline before claiming
    an improvement.
4.  **Compare alternatives:** use small experiments when the decision is
    consequential.
5.  **Separate deterministic logic from model judgement:** use code for
    explicit rules and LLMs for tasks that genuinely need language
    understanding.
6.  **Test failure modes:** include outdated sources, scope differences,
    ambiguous dates, malformed model output, missing evidence, and
    malicious documents.
7.  **Keep an engineering journal:** record the problem, hypotheses,
    alternatives, experiment, result, and conclusion.
8.  **Document architecture decisions:** create or update ADRs when a
    significant choice is made.
9.  **Avoid premature microservices:** begin with a modular application;
    split services when deployment, scaling, reliability, or team
    boundaries justify it.
10. **Avoid premature multi-agent design:** introduce multiple agents
    only when a simpler workflow is insufficient.
11. **Control cloud costs:** use local infrastructure first and tear
    down temporary AWS resources.
12. **Make limitations visible:** document what Chronos cannot reliably
    determine.

------------------------------------------------------------------------

## 20. Risks and Mitigations

  -----------------------------------------------------------------------
  Risk                    Potential impact        Mitigation
  ----------------------- ----------------------- -----------------------
  Incorrect claim         False or distorted      Schema validation,
  extraction              knowledge               evidence spans,
                                                  human-reviewed samples

  Incorrect date          Wrong historical        Preserve date types and
  interpretation          answers                 provenance; test
                                                  temporal cases

  False contradiction     Valid claims            Compare scope, version,
  detection               incorrectly marked as   and time before
                          conflicting             classifying

  Poor source quality     Misleading conclusions  Source metadata,
                                                  provenance,
                                                  corroboration,
                                                  source-quality
                                                  evaluation

  Hallucinated answers or Loss of trust           Evidence-constrained
  citations                                       generation and citation
                                                  validation

  Prompt injection in     Unsafe tool use or data Treat content as
  documents               exposure                untrusted; isolate
                                                  instructions and
                                                  enforce tool
                                                  permissions

  Model variability       Inconsistent outcomes   Version prompts/models,
                                                  repeat tests, track
                                                  confidence and errors

  Distributed-system      Slow development and    Start modular and
  complexity              operational burden      local; introduce
                                                  Kubernetes when
                                                  justified

  Cloud cost growth       Unexpected spending     Budgets, alerts, small
                                                  environments, cleanup

  Overly ambitious scope  Incomplete project      Milestone-based
                                                  delivery and explicit
                                                  non-goals
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 21. Initial Release Acceptance Criteria

The first meaningful Chronos release should demonstrate the following
end-to-end behaviour:

1.  A user can ingest a small collection of versioned documents from
    supported formats.
2.  Chronos records source and document-version metadata.
3.  It extracts structured claims and links them to evidence.
4.  It stores claims with scope and temporal metadata.
5.  A user can search for relevant claims.
6.  Chronos can distinguish at least the benchmarked cases of an update,
    a contradiction, and a scope difference.
7.  A user can ask a question and receive an answer with traceable
    evidence.
8.  Chronos can state that evidence is insufficient or a conflict
    remains unresolved.
9.  A changed claim can produce a basic impact report.
10. The core workflow has automated tests and benchmark measurements.
11. The application can run locally in containers.
12. The architecture and major technology decisions are documented.

These criteria define a credible first release. Advanced scalability,
high availability, extensive source coverage, and production-grade EKS
operations are later stages.

------------------------------------------------------------------------

## 22. Open Design Questions

These questions should be resolved through experiments and ADRs rather
than assumed in advance:

-   Which local embedding model gives the best retrieval quality for
    Chronos' domains?
-   Which local LLM offers the best balance of extraction accuracy,
    structured-output reliability, speed, and hardware requirements?
-   Should vector search initially use Qdrant, pgvector, or FAISS?
-   At what point does a graph database provide enough value to justify
    its operational cost?
-   Which claims should require human approval before becoming active
    knowledge?
-   How should source credibility be represented without reducing it to
    an oversimplified universal score?
-   How should Chronos represent conflicting evidence when neither
    source can be preferred?
-   Which workloads benefit from independent deployment and scaling?
-   Is EKS preferable to ECS for the actual deployment requirements,
    beyond its value as a learning objective?
-   Which workloads, if any, should use AWS-managed foundation models?

------------------------------------------------------------------------

## 23. Project Success

Chronos is successful as a learning and engineering project when it
demonstrates more than a working chatbot.

It should demonstrate that its claim-oriented, temporal, evidence-driven
approach can improve measurable outcomes over simpler RAG baselines on a
controlled benchmark, while making its uncertainty and limitations
visible.

It should also demonstrate sound engineering judgement: the ability to
explain why each major technology was selected, what alternatives were
considered, what trade-offs were accepted, how the system is tested, and
when the architecture should change.

**The intended outcome is both a useful evolving-knowledge system and a
defensible body of engineering work across LLMs, data systems, cloud
infrastructure, Kubernetes, and AWS.**

------------------------------------------------------------------------

## 24. Reference Links

-   Python documentation: https://docs.python.org/3/
-   PyTorch: https://pytorch.org/
-   Hugging Face: https://huggingface.co/docs
-   Sentence Transformers: https://www.sbert.net/
-   Ollama: https://ollama.com/
-   PostgreSQL: https://www.postgresql.org/docs/
-   Qdrant: https://qdrant.tech/documentation/
-   Neo4j: https://neo4j.com/docs/
-   LangChain: https://python.langchain.com/docs/
-   LangGraph: https://langchain-ai.github.io/langgraph/
-   FastAPI: https://fastapi.tiangolo.com/
-   Docker: https://docs.docker.com/
-   Kubernetes: https://kubernetes.io/docs/
-   Helm: https://helm.sh/docs/
-   Amazon EKS: https://docs.aws.amazon.com/eks/
-   AWS documentation: https://docs.aws.amazon.com/
-   AWS Skill Builder: https://skillbuilder.aws/
-   RAGAS: https://docs.ragas.io/
-   Arize Phoenix: https://phoenix.arize.com/

------------------------------------------------------------------------

**End of document.**
