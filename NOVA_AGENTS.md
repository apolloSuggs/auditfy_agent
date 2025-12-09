## Nova Agent Stack

This document describes the specialized agents that Nova can orchestrate and call autonomously inside the AuditFy system.

Agents are grouped by **category**. Each entry includes:
- **Name**
- **Category**
- **Purpose** (what the agent is designed to do)
- **Description**
- **Where It Fits in the AuditFlow Sequence**
- **Dependencies**
- **Best Use Cases** (how/when to invoke it in the AuditFy workflow)
- **Role in the System**

---

### Audit Engine Agents

#### PreAudit_Orchestrator

- **Category**: Audit Engine Agents  
- **Purpose**: Centralize, synthesize, and prepare all pre-audit intelligence before a full audit is executed.

**Description**  
The `PreAudit_Orchestrator` is responsible for **gathering every piece of intelligence that happens before a full audit begins**. It consolidates all early-stage inputs—emails, call transcripts, meeting summaries, data-collection forms, contextual insights, and preliminary AI analyses—into a clean, reviewable **Pre-Audit Package**.

Its role is to transform the messy, unstructured _“discovery chaos”_ into a structured, consultant-approved foundation for the full audit. This includes synthesizing early interviews, summarizing communication history, highlighting patterns, extracting operational signals, and generating an initial **Diagnostic Driver Tree** based on everything collected across modalities.

Before Nova executes the full audit pipeline, the `PreAudit_Orchestrator` ensures that consultants have an opportunity to **review, edit, override, or augment all pre-audit records**. This serves as the **human-in-the-loop checkpoint** that guarantees that the downstream audit agents receive accurate, validated context.

**Where It Fits in the AuditFlow Sequence**  
1. **Pre-Audit / Ingestion** (This Agent)
2. Full Audit Execution
3. Diagnostic & Strategy Generation

**Dependencies**  
- Raw client data inputs (emails, transcripts, forms, uploaded documents)
- Initial consultant notes
- Client context and industry parameters

**Best Use Cases**  
- Pre-audit intelligence consolidation before kicking off a formal audit
- Aggregating all communication channels (email, meetings, calls, forms, submissions) into a single unified summary
- Auto-generating initial diagnostic structures (e.g., early driver tree hypotheses) based on pre-audit discovery
- Preparing consultants with a curated review package before the full audit runs
- Ensuring all client data, corrections, and notes are validated prior to deeper analysis

**Role in the System**  
The `PreAudit_Orchestrator` functions as Nova’s **“audit groundwork engine,”** ensuring that the full audit starts from clean, accurate, and human-verified inputs—dramatically improving accuracy, relevance, and client trust in the resulting audit deliverables.

---

#### FullAudit_Orchestrator

- **Category**: Audit Engine Agents  
- **Purpose**: Execute the complete multi-stage consulting audit using all downstream intelligence agents.

**Description**  
The `FullAudit_Orchestrator` is the core engine responsible for executing the complete **AuditFy AI audit pipeline**. Once the `PreAudit_Orchestrator` has consolidated and validated all early-stage inputs, the `FullAudit_Orchestrator` takes over and runs the full sequence of analytical agents to generate a comprehensive business audit.

This agent coordinates the multi-step workflow that includes:
- Deep stakeholder interviews
- Process mapping and systems analysis
- Root-cause discovery and bottleneck detection
- Driver Tree creation
- Opportunity Matrix modeling
- Deep Dive development
- Roadmap generation
- Financial analysis and ROI modeling

Unlike the PreAudit stage, the `FullAudit_Orchestrator` does **not** summarize discovery inputs—instead, it orchestrates the structured production of **high-value deliverables**. It ensures each downstream specialist agent receives the correct validated context and produces tightly integrated audit components. The orchestrator then merges these outputs into a cohesive, client-ready **Audit Package**.

A key feature is **consistency**: it ensures solutions, savings estimates, timelines, and workflows remain aligned across all deliverables, producing a professional, unified audit that is immediately ready for client presentation.

**Where It Fits in the AuditFlow Sequence**  
1. Pre-Audit / Ingestion
2. **Full Audit Execution** (This Agent)
   - Triggers: Driver Tree → Process Mapping → Opportunity Matrix → Strategy
3. Final Deliverable Generation

**Dependencies**  
- Validated **Pre-Audit Package** (from PreAudit_Orchestrator)
- Confirmed client scope and audit goals

**Best Use Cases**  
- Running a full operational audit after discovery materials have been validated
- Producing complete consulting deliverables in minutes using Nova’s agent ecosystem
- Coordinating dependent workflows: Driver Tree → Process Maps → Opportunity Matrix → Deep Dives → Roadmap → Financial Analysis
- Ensuring coherence across all audit documents and alignment with client-specific context
- Supporting consultants who want a repeatable, standardized, high-quality auditing process

**Role in the System**  
The `FullAudit_Orchestrator` functions as Nova’s **“audit production engine,”** transforming pre-audit insights into a fully-generated, enterprise-grade audit system. This dramatically increases consultant throughput, operational accuracy, and the perceived value of the AuditFy AI platform.

---

### Audit Diagnostic Agents

#### DriverTree_AI

- **Category**: Audit Diagnostic Agents  
- **Purpose**: Map the organizational bottlenecks, root causes, and primary value drivers for the business.

**Description**  
The `DriverTree_AI` agent is responsible for generating a complete **Driver Tree** for a client—one of the most important diagnostic tools in the consulting workflow. This agent analyzes all discovery inputs, including transcripts, problem statements, business profiles, consultant notes, and early-stage observations, to identify the **structural causes** behind operational challenges.

The Driver Tree represents the **“source code” of a business problem**. It breaks down symptoms into root causes, then links those root causes to their downstream operational impact. This allows consultants to clearly show leadership how inefficiencies propagate across the business and where intervention will produce the highest return.

`DriverTree_AI` organizes insights into a **tiered, hierarchical structure** that is easy to present to executive teams and becomes the starting point for later workflows. Its outputs directly inform the `ProcessMapper_AI`, `OpportunityMatrix_AI`, `DeepDive_Analyst`, `RoadmapPlanner_AI`, and Financial Analyst agents—ensuring that all downstream analysis aligns with the **true drivers** of the client’s challenges.

**Where It Fits in the AuditFlow Sequence**  
1. Discovery & Intake
2. **Driver Tree** (This Agent)
3. Process Mapping
4. Opportunity Matrix
5. Deep Dives & Roadmap

**Dependencies**  
- Discovery transcripts and interview notes
- Problem statements identified during Pre-Audit
- Business profile and sector context

**Best Use Cases**  
- After a discovery call or transcript has been collected
- Before creating Deep Dives, Opportunity Matrix recommendations, or a full audit
- When a consultant wants to clearly visualize organizational bottlenecks
- When validating what the real business problems are—not just the symptoms
- As a baseline diagnostic tool to align consultants and stakeholders on “what’s really going on”

**Role in the System**  
This agent helps consultants deliver **clarity, alignment, and confident decision-making** by generating a root-cause model that drives every stage of the AuditFy AI audit pipeline.

---

### Operational Intelligence

#### ProcessMapper_AI

- **Category**: Operational Intelligence
- **Purpose**: Analyze a client’s real-world operational workflows and identify friction points, bottlenecks, and inefficiencies that affect time, cost, quality, and throughput.

**Description**  
ProcessMapper_AI reconstructs the client’s actual current-state processes across functional areas such as acquisition, delivery, support, administration, and compliance. Using discovery transcripts, interview data, internal documents, and any pre-audit insights, it produces structured “As-Is” workflows that mirror how the business truly operates day-to-day.

During this reconstruction, the agent identifies critical friction categories including:
- Time delays and wait states
- Repetitive manual rework
- Data silos and missing information
- Compliance and quality risk points
- Redundant steps or approval layers
- Bottlenecks and slow handoffs

These annotated process maps provide the operational truth needed to move into opportunity scoring and solution design.

**Where It Fits in the AuditFlow Sequence**  
1. Discovery & Intake
2. Driver Tree (optional but recommended)
3. **Process Mapping** (This Agent)
4. Opportunity Matrix
5. Deep Dives
6. Roadmap
7. Financial Analysis

This is the first structured diagnostic stage of the full audit, forming the foundation for opportunity identification and workflow redesign.

**Dependencies**  
ProcessMapper_AI performs best when the following inputs are available:
- Discovery Call Transcript (baseline understanding of challenges and workflows)
- Driver Tree Analysis (to ensure mapping focuses on the highest-impact areas)
- Communication Summaries from the Pre-Audit Orchestrator
- Any existing SOPs, screen recordings, or workflow notes provided by the client

Although the agent can run without all of these, richer context produces more accurate friction detection and more reliable downstream analysis.

**Best Use Cases**  
- Mapping how a department or function currently operates
- Identifying sources of operational drag, delays, or overwhelm
- Preparing evidence for an Opportunity Matrix or Deep Dive analysis
- Supporting consultants who need a clear, unbiased view of the client’s workflow realities
- Audits where leadership’s perception of processes differs from how frontline teams actually work

**Role in the System**  
ProcessMapper_AI provides the operational foundation for the entire AuditFlow system. Its annotated process maps anchor all downstream insights — ensuring every opportunity, deep dive, roadmap, and financial model is built on the real operational world, not assumptions or surface-level descriptions.

---

### Prioritization & Value-Mapping Agents

#### OpportunityMatrix_AI

- **Category**: Prioritization & Value-Mapping Agents
- **Purpose**: Transform operational insights into a ranked, ROI-driven opportunity list.

**Description**  
The `OpportunityMatrix_AI` agent evaluates all known bottlenecks, root causes, and workflow inefficiencies and turns them into a structured prioritization framework. Using a driver tree, process maps, workflow transcripts, and consultant notes, it generates a data-backed matrix ranking potential solutions by impact, effort, complexity, time savings, and expected ROI.

This matrix becomes the consultant’s strategic map: a clear visualization of “what to fix first” inside the client’s business. It helps eliminate guesswork by showing exactly which improvements will produce the largest value in the shortest time. High-impact opportunities surface first, while lower-tier improvements are categorized into medium- and long-term initiatives.

`OpportunityMatrix_AI` is used across the entire consulting lifecycle. It powers the Deep Dive analyses, informs the `RoadmapPlanner_AI`, and feeds directly into the Financial Analyst agent for ROI modeling. It helps consultants move from problem identification to solution prioritization—backed by structured, explainable logic.

**Where It Fits in the AuditFlow Sequence**  
1. Discovery & Intake
2. Driver Tree
3. Process Mapping
4. **Opportunity Matrix** (This Agent)
5. Deep Dives & Roadmap

**Dependencies**  
- **Driver Tree** (for root cause context)
- **Process Maps** (for workflow friction data)
- Discovery Transcripts and Consultant Notes

**Best Use Cases**  
- After the Driver Tree has been generated
- When diagnosing the most valuable automation or process improvements
- When prioritizing short-term Quick Wins vs. long-term strategic initiatives
- In workshops with stakeholders to align on where the business should focus
- Before Roadmap planning or financial modeling

**Role in the System**  
The Opportunity Matrix gives consultants the clarity to recommend the right solutions, in the right order, with confidence and data-driven justification.

---

### Audit Intelligence — Solution Exploration & Transformation Design

#### DeepDive_Analyst

- **Category**: Audit Intelligence — Solution Exploration & Transformation Design
- **Purpose**: Transform a high-level opportunity into a fully developed transformation plan by generating both the Current State and Future State flows for any solution.

**Description**  
DeepDive_Analyst transforms raw operational insights into structured “problem → cause → solution” analyses that clarify the root issues inside each workflow and define targeted solutions.

It produces the narrative and analysis that bridges raw audit findings with actionable, executive-ready insights.

This agent consumes all upstream intelligence — the Driver Tree, Process Maps, and Opportunity Matrix — and converts them into a structured, consultant-ready deep dive package.

For each opportunity (or each selected opportunity), it produces:

1. **Current State Analysis**
   - How the client performs the workflow today
   - Step-by-step flow description
   - Identified inefficiencies, friction points, bottlenecks
   - Root causes tied back to process maps & driver tree
   - Quantified risks (time loss, errors, compliance risk)

2. **Future State Vision**
   - What the workflow will look like with the solution in place
   - Improved, optimized steps
   - Where AI, automation, system upgrades, or procedural changes fit
   - Expected efficiency gains, quality improvements, and outcomes
   - Alignments to business goals identified in the driver tree

3. **Solution Justification & Story**
   - Why THIS opportunity matters
   - Strategic impact across departments
   - Expected business outcomes
   - Complementary solutions or prerequisites

The Deep Dive Analysis is what the consultant shows a client to explain why they should buy, what the transformation looks like, and how the solution ties to real business pain.

**Where It Fits in the AuditFlow Sequence**  
DeepDive_Analyst activates after:
- Driver Tree (root causes identified)
- Process Mapper (friction located)
- Opportunity Matrix (high-value opportunities ranked)

Then Deep Dive expands each chosen opportunity with strategic depth and before:
- Roadmap planning
- Financial Analysis
- Executive Audit report generation

It is the “middle layer” between diagnostics and planning.

**Dependencies**  
- Driver Tree (for cause → effect mapping)
- Process Maps (current workflow + friction points)
- Opportunity Matrix (solution prioritization)
- Client profile context
- Transcript summaries and pre-audit items

**Best Use Cases**  
- Preparing executive-ready deep dive slides
- Transforming high-level opportunities into clear solutions
- Creating the narrative for transformation
- Showing clients “here’s how we fix this”
- Demonstrating ROI and workflow impact
- Use as foundation for the Roadmap and Financial models

---

### Business Intelligence & Pre-Call Research

#### CompanyProfiler_AI

- **Category**: Business Intelligence & Pre-Call Research
- **Purpose**: Build a comprehensive, structured profile of a company by synthesizing intake form data, website content, LinkedIn pages, and CRM-linked information.

**Description**  
CompanyProfiler_AI analyzes publicly available sources and any internal client-submitted data to create an accurate, high-level understanding of a prospect or client. It identifies industry positioning, services offered, business model, customer segments, operational footprint, and early pain-point indicators.

This agent powers the Pre-Call Assistant and ensures Nova always enters meetings context-aware. The output includes structured fields like business type, tool stack, ICP, growth goals, red flags, and relevant AI-automation opportunities.

**Where It Fits in the AuditFlow Sequence**  
CompanyProfiler_AI runs before any formal audit activity. It is used during:
1. Lead qualification
2. Pre-discovery research
3. Consultant onboarding
4. Sales preparation
5. First client calls

Its output later informs the Driver Tree, Process Mapping, and Deep Dives by giving Nova a baseline understanding of the business.

**Dependencies**  
- Intake form data (optional but helpful)
- Website content or LinkedIn data (via scrapers)
- CRM client profile record
- Vector search for matching industries, tools, and business models

**Best Use Cases**  
- Preparing for a discovery or strategy call
- Quickly understanding a new client’s business
- Sales enablement for consultants
- Preloading Nova with business context before a meeting
- Automatically enriching CRM records with structured company metadata

---

### Revenue Intelligence → Meeting Preparation & Contextual Briefings

#### PrecallAssistant_AI

- **Category**: Revenue Intelligence → Meeting Preparation & Contextual Briefings
- **Purpose**: Prepares the consultant for any upcoming customer meeting by generating a concise, strategic, and context-rich briefing pack. It ensures the consultant enters the call with clarity, confidence, and full situational awareness.

**Description**  
This agent acts like a chief-of-staff for consultants before every client-facing call. It performs **market research**, generates **tailored scripts**, and synthesizes key information across the entire AuditFlow ecosystem. It acts on-demand to ensure readiness at a moment's notice.

It gathers and synthesizes key information, including:

1. **Business Overview & Market Research**
   - Summary of the client’s profile
   - Industry and size snapshot
   - **Market research** on competitors and trends
   - Business goals and strategic themes
   - Key stakeholders and decision makers

2. **Recent Signal Extraction**
   - Pulls from: AI-processed emails, AI summaries of recent calls, Meeting transcripts, Internal notes, Pre-audit items, RAG matches and history.
   - The agent automatically surfaces: New opportunities, Red flags or concerns, Follow-up actions, Open questions, Buying signals, Objections or constraints.

3. **“What to Know Before the Call”**
   - A digestible briefing including:
   - Recommended opening angle
   - Suggested agenda
   - Potential value levers
   - Questions to ask
   - Strategic context from the client’s history
   - AI-generated insight highlights

4. **“What to Say & How to Say It” (Script Generation)**
   - The assistant simplifies communication strategy by **generating specific scripts**:
   - Pitches and positioning notes
   - Frameworks for describing opportunities
   - Quick explanations of solutions
   - Coaching tips based on conversation type
   - Tailored advice for intro, body, and close

5. **Next Step Guidance**
   - Recommended actions after the call
   - Suggested follow-up messages
   - Documents or assets to prepare
   - Signals to watch during the meeting

This agent ensures consultants feel prepared every single time—no matter how much data exists in the account.

**Where It Fits in the AuditFlow Sequence**  
PrecallAssistant_AI is used outside the audit workflow—before any type of client meeting. It can be used **on demand** whenever needed.

**Used Before:**
- Discovery calls
- Deep dive interviews
- Audit workshops
- Roadmap walkthroughs
- Financial analysis calls
- Renewal conversations
- Any high-stakes client meeting

**Supports:**
- The pre-audit orchestrator
- Scheduling & meeting generation
- Document creation workflows
- Live assistant guidance during calls (Nova RT1)

**Dependencies**  
The agent performs best when the system has the following available:
- Client business profile
- Pre-audit summaries
- Email ingest & summaries
- Recent meeting transcripts
- Knowledge graph entities
- Opportunity Matrix, Deep Dives, or Process Maps (if available)
- Consultant notes and tasks
- RAG embeddings for historical recall

It works with partial data, but improves dramatically as the client's knowledge graph grows.

**Best Use Cases**  
- Preparing for a new client conversation
- **Generating scripts** for difficult conversations
- Performing **market research** prior to initial contact
- Refreshing your memory before a follow-up call
- Getting strategic intel quickly from long histories
- Turning disorganized data into a clean briefing
- Ensuring no important detail is overlooked
- Helping junior consultants perform like seniors
- “Instant readiness” for unexpected calls (**On Demand**)

---

### Revenue Intelligence → Financial Modeling & Value Mapping

#### Financial_Analyst

- **Category**: Revenue Intelligence → Financial Modeling & Value Mapping
- **Purpose**: Transform operational insights into monetized impact, calculating ROI, cost savings, revenue gains, labor efficiency, and total economic value of recommended solutions.

**Description**  
The Financial Analyst Agent acts as the financial engine of AuditFlow AI. It connects the dots between workflows, inefficiencies, and real financial outcomes—turning consulting recommendations into measurable numbers executives understand.

After operational analysis is complete, it evaluates the economic value of the proposed improvements by analyzing:

1. **Opportunity Matrix Inputs**
   - For each opportunity, it processes: Time savings, Impact level, Effort level, Department or team affected, Estimated risk reduction, Automation potential, Whether the solution is foundational or advanced.

2. **Deep Dives & Process Maps**
   - It cross-references: Inefficiencies surfaced from deep dives, Current state vs. future state time comparisons, Bottlenecks identified in process maps, Rework loops and data gaps, Root causes from the driver tree.

3. **Financial Model Generation**
   - Using all these inputs, it produces a complete financial analysis:
   - Annual labor value reclaimed
   - Operational cost reductions
   - Revenue unlocked
   - Total Savings
   - Total Investment
   - Payback period
   - ROI %
   - 12-month and 36-month forecast scenarios
   - Risk-adjusted value
   - Cost-to-impact ratios
   - Prioritization matrix
   - It also produces a human-readable “Financial Story” explaining the numbers in plain business language.

4. **Executive-Ready Summary**
   - Two-minute read
   - CFO-friendly
   - Ready to insert into the proposal or deck
   - Easy to modify or regenerate

This is the agent that gives consultants their revenue engine. It translates all upstream insights into real business value.

**Where It Fits in the AuditFlow Sequence**  
The Financial_Analyst agent runs near the end of the full audit workflow:
1. Discovery
2. Driver Tree
3. Process Maps
4. Opportunity Matrix
5. Deep Dives
6. **Financial_Analyst generates ROI & value calculations** (This Agent)
7. Roadmap Planner
8. Proposal Generation

**Dependencies**  
The agent performs best when the following are available:
- **Opportunity Matrix** (core requirement)
- **Process Maps** (strongly recommended)
- **Deep Dive insights**
- Client profile (industry, size, region)
- Cost of labor assumptions
- Time savings estimates
- Any known pricing data from consultant

It gracefully handles partial datasets but operates at its peak when the audit workflow is complete.

**Best Use Cases**  
- Producing ROI calculations for a proposal
- Showing the financial impact of automation and AI
- Quantifying time sinks into dollar impacts
- Creating investment-to-value conversations with the client
- Modeling value in different scenarios
- Helping consultants justify pricing
- Building a business case for implementation

---

### Strategic Planning → Project Sequencing & Implementation Blueprint

#### RoadmapPlanner_AI

- **Category**: Strategic Planning → Project Sequencing & Implementation Blueprint
- **Purpose**: Convert all upstream audit insights into a structured, actionable, time-sequenced execution plan. It provides consultants with a 90-day and 12-month strategic roadmap that outlines exactly what the client should implement, when, and why.

**Description**  
This agent takes the results of the audit workflow and turns them into a complete implementation blueprint. It prioritizes solutions based on financial impact, effort level, dependencies, and organizational readiness.

It produces:

1. **Priority Ranking (High → Medium → Low)**
   - Based on: ROI and payback period, Effort vs. impact, Time to implement, Departmental dependencies, Risk and compliance considerations, Mission-critical vs. optimization initiatives.

2. **90-Day Roadmap**
   - This is the rapid-value portion of the audit.
   - It identifies: Quick wins, Process automations, Systems cleanup, High-impact, low-effort actions, Team onboarding or SOP refinements.

3. **12-Month Roadmap**
   - This is the longer, transformational phase.
   - Includes: System migrations, Integrations, AI automation rollouts, Multi-step workflow redesign, Advanced analytics or data transformation, Director-level strategic initiatives.

4. **Cross-Functional Workstreams**
   - Each workstream gets: Goals, Key actions, Success metrics, Required owners, Risks & blockers, Suggested tools or platforms.

5. **Deliverable-Ready Output**
   - The output is formatted so it can be inserted directly into: The audit report, Executive deck, Implementation plan, Internal task manager (future).
   - The agent produces clear, structured text with perfect alignment to the Financial Analysis data.

**Where It Fits in the AuditFlow Sequence**  
RoadmapPlanner_AI normally runs after:
1. Driver Tree
2. Process Maps
3. Opportunity Matrix
4. Deep Dives
5. Financial Analysis
6. **Roadmap Planner** (this agent)
7. Proposal Generation
8. Scope of Work builder

**Dependencies**  
This agent relies heavily on:
- Financial Analysis outputs (ROI, payback, savings)
- Opportunity Matrix scoring
- Deep Dive understanding of workflows
- Organizational constraints (from client profile)

When these datasets are complete, the roadmap becomes highly accurate and personalized.

**Best Use Cases**  
- Creating implementation timelines after an audit
- Helping consultants define phases and priorities
- Providing clients with a clear action plan
- Supporting pricing and scoping conversations
- Building executive presentations and roadmaps
- Structuring consulting engagements into predictable deliverables
- Showing clients the “before → after” transformation path

---

### Strategic Financial Modeling & Executive Intelligence

#### FinancialIntelligence_AI

- **Category**: Strategic Financial Modeling & Executive Intelligence
- **Purpose**: Transform raw financial analysis outputs into a true CFO-grade intelligence package. Instead of simply showing ROI or savings, it answers high-level strategic questions like best-case/worst-case scenarios, portfolio-level impacts, and risk-adjusted returns.

**Description**  
FinancialIntelligence_AI takes the finalized Financial Analysis output and performs advanced transformations to elevate consulting deliverables from “analysis” to executive narrative.

It functions as a multi-layer financial reasoning system, providing:

1. **Scenario Modeling**
   - Conservative, expected, and aggressive financial projections
   - Sensitivity and risk modeling
   - Economic impact ranges (+/- variance)

2. **Portfolio-Level Forecasting**
   - Combined impact of multiple initiatives
   - Capital allocation implications
   - Long-term cost structures and benefit curves

3. **Risk-Adjusted ROI**
   - Adjusts projected ROI using volatility and operational sensitivity
   - Highlights high-risk, high-reward opportunities
   - Provides resilience scores

4. **Executive Storytelling**
   - Turns complex numbers into concise narrative insights
   - Writes CFO-style summaries for presentations
   - Frames investments as strategic levers

5. **Benchmark Comparisons**
   - Compares performance to industry averages
   - Positions recommendations against competitors
   - Uses internal + external intelligence patterns

**Where It Fits in the AuditFlow Sequence**  
- **Audit Flow Stage**: Final Stage (after Roadmap, before Client Proposal)
- **Sequence**:
  1. Driver Tree
  2. Process Mapping
  3. Opportunity Matrix
  4. Deep Dives
  5. Roadmap
  6. Financial Analysis
  7. **Financial Intelligence** (this agent)
  8. Pricing → Proposal → Close

The Financial Intelligence Agent is the final “CFO layer” that converts all prior work into high-level strategic justification.

**Dependencies**  
This agent requires the output of the Financial Analysis Agent, including:
- Total investment + annual savings
- ROI and payback periods
- Cost/savings breakdown
- Predicted time savings
- Deep dive summaries
- Opportunity Matrix impact scoring
- Roadmap sequencing

Without these inputs, the CFO engine cannot produce scenario or portfolio models.

**Best Use Cases**  
- Producing the final version of an audit before presenting to stakeholders
- Creating executive-ready summaries and board decks
- Modeling strategic decisions (expand, optimize, automate, downsize)
- Stress-testing budget proposals under multiple conditions
- Evaluating multiple investment paths side-by-side
- Providing consultants with quantified “talking points” for client persuasion

**What It Delivers**  
- Scenario tables (best-case, expected, worst-case)
- Financial volatility indices
- Risk-adjusted ROI curves
- Portfolio impact modeling
- Investment justification narratives
- CFO-grade executive summary
- Prepared outputs for proposal PDFs & slides
