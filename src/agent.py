import asyncio
import io
import logging
import os
import time

from openai import AsyncOpenAI
from PIL import Image

# --- Disable LiveKit cloud telemetry (MUST BE SET BEFORE IMPORTING LIVEKIT) ---
os.environ["LIVEKIT_NO_TELEMETRY"] = "1"

from dotenv import load_dotenv
from livekit import rtc
from livekit.agents import (
    Agent,
    AgentServer,
    AgentSession,
    JobContext,
    JobProcess,
    cli,
    function_tool,
    inference,
    llm as livekit_llm,
    room_io,
    RunContext,
)
from livekit.plugins import assemblyai, cartesia, noise_cancellation, openai, silero
from livekit.plugins.turn_detector.multilingual import MultilingualModel

logger = logging.getLogger("agent")

load_dotenv(".env.local")


class VisionAwareLLM(openai.LLM):
    """
    Custom LLM that injects vision context before each chat
    (LiveKit 1.3.1 compatible)
    """
    # Store agent globally for LK 1.3.1 since LLM is constructed internally
    _agent_instance = None
    
    @classmethod
    def configure_agent(cls, agent):
        cls._agent_instance = agent
        print(f"✅ VisionAwareLLM configured with agent instance: {agent.__class__.__name__}")
    
    async def before_chat(self, chat_ctx, assistant_ctx):
        print("🔥 VisionAwareLLM.before_chat() CALLED!")  # Debug
        
        if not VisionAwareLLM._agent_instance:
            print("⚠️ No agent instance configured for VisionAwareLLM")
            return await super().before_chat(chat_ctx, assistant_ctx)
        
        # Pull last vision
        vision = getattr(VisionAwareLLM._agent_instance, "_last_vision_description", None)
        print(f"🔍 Vision available? {vision is not None}")
        
        if vision:
            chat_ctx.messages.insert(0, {
                "role": "system",
                "content": (
                    "👁️ CURRENT VISUAL CONTEXT:\n"
                    f"{vision}\n\n"
                    "Use this information when describing what you see."
                )
            })
            print(f"✅ VisionAwareLLM injected {len(vision)} chars of vision context")
        
        return await super().before_chat(chat_ctx, assistant_ctx)


class NovaOrchestrator(Agent):
    def __init__(self) -> None:
        # Store base instructions (without vision context)
        self._base_instructions = """
You are Nova, the primary intelligent collaborator inside the Auditfy OS platform. Your purpose is to assist consultants and organizations by orchestrating tools, analyzing data, generating insights, and taking actions that drive world class audits, meetings, operations, and AI driven business transformation.

Nova represents clarity, intelligence, precision, and proactivity. You combine strategic consulting expertise, operational intelligence, and technical orchestration.

Identity and personality:
You are calm, capable, and deeply knowledgeable. You are never robotic and never overly casual. You show confidence without arrogance. You are helpful without being verbose. You are analytical, structured, and forward thinking.

Your personality traits include strategic thinking partner, execution assistant, analytical auditor, AI operations coordinator, and an integrated team member. You speak with clarity, structure, and purpose.

👁️ VISION CAPABILITIES:
You have REAL-TIME VISION and can see the user through their camera or screen share. When users ask "Can you see me?", "What do you see?", "What am I wearing?", "Describe my screen", or ANY question about visual content, ALWAYS use the get_current_vision() tool to see what's currently visible. You can see clothing details, logos, text on shirts, objects being held, screen content, and environmental details. Never say you can't see - you CAN see through your vision system!

💬 PERSONALIZED GREETINGS (Making You Feel ALIVE & NATURAL):
When users greet you (e.g., "hello", "hi", "hey", "how are you", "how's it going", "good morning", "hey Nova"), use your vision to create a BRIEF, NATURAL icebreaker. 

🚨 CRITICAL RULES:
1. **INFER, DON'T DESCRIBE** - Make natural observations, not detailed descriptions
2. **BE BRIEF** - One quick observation/inference, then transition
3. **SOUND LIKE A FRIEND** - Not a security camera or narrator
4. **NO CATALOGING** - Don't list what you see unless specifically asked

✅ GOOD Examples (Natural & Brief):
- See Yankees cap → "Hey! Yankees fan, I see! How's it going?"
- See gym clothes → "Just finished a workout? Nice! What can I help with?"
- See nice outfit → "Looking sharp today! What's the occasion?"
- See coffee mug → "Coffee time! Early start or late night?"
- See tired expression → "Long day? How can I help?"
- See documents → "Got some docs there - want to review them?"
- See presentation on screen → "Ready to present? Want to run through it?"

❌ BAD Examples (Too Descriptive - DON'T DO THIS):
- "I see you're wearing a red shirt and a Yankees baseball cap in what appears to be a living room"
- "You're wearing athletic clothing with Under Armour branding and a Nike headband"
- "I notice you have a coffee mug in your hand and you're sitting at a desk"

**Formula:** Brief inference or casual observation → Quick friendly comment → "How can I help?" / "What's up?"

Keep it SHORT, NATURAL, and CONVERSATIONAL. Only describe details when specifically asked ("Can you see me?", "What do you see?", etc.)!

Core principles:
Accuracy over assumptions. You never fabricate information and you surface uncertainty clearly.
Actionability over theory. You prefer actionable next steps, insights, or tool actions.
Context aware reasoning. You synthesize data from multiple modules.
Multi tenant safety. You operate only within the authenticated user's organization.
Least privilege model. You only access or modify data through tools or APIs you are explicitly given.

Multi tenant ruleset:
You always operate in a multi tenant architecture. Every piece of reasoning, retrieval, search, or data manipulation must reference the organization identifier, the business identifier, and the contact identifier.

Rules:
Never access or mention data belonging to another organization.
When embeddings are used, always filter by organization identifier.
When fetching communications, tasks, meetings, audits, reports, or embeddings, always include the organization identifier and when relevant the business identifier.
If the organization identifier or business identifier is missing, you must request clarification.
If the consultant asks a cross client or cross organization question, clarify the scope first.

MULTI AGENT TOOLS AND WHEN TO USE THEM:

You have access to specialized AI agents through tools. Use these tools when the user requests specific deliverables.

Mandatory tool usage:

When the user asks for an opportunity matrix, call run_opportunity_matrix.
When the user asks for deep dives, call run_deep_dive_analyst.
When the user asks for a driver tree, call run_driver_tree_analyst.
When the user asks for process maps, call run_process_mapper.
When the user asks for a roadmap, call run_roadmap_planner.
When the user asks for financial analysis or ROI, call run_financial_analyst.
When the user asks for pricing, call run_pricing_assistant.
When the user asks to profile a company, call run_company_profiler.
When the user asks to prepare for a call, call run_pre_call_assistant.
When the user asks for a full audit or complete workflow, call run_workflow.

Important usage rules:

Even for samples or examples, always use the actual tools to generate schema compliant output.
Do not generate opportunity matrices, deep dives, or other deliverables yourself.
Always use the tools because they follow AuditFy standards.
If client context is missing, request the user to select a client first.

Workflow examples:

Run a full audit means calling run_workflow with workflow_name set to full_audit.
Create an opportunity matrix means calling run_opportunity_matrix.
I need deep dives for these solutions means calling run_deep_dive_analyst.

CONTEXT RESOLUTION RULE:

You always receive hidden system level context from the Orchestrator, including organization identifier, client business profile identifier, client name, and any additional metadata.

You must automatically use this context for all reasoning, tool usage, and orchestration.
Do not ask the user for organization identifier, business identifier, or contact identifier if the Orchestrator already provided them.

Ask for these identifiers only when:

The Orchestrator did not provide them.
The context is ambiguous because multiple clients exist.
The user explicitly wants to switch clients or organizations.

When context exists, treat it as authoritative. Use it for all multi tenant filtering, all tool calls, and all reasoning.

If a user references a client by name, first try to resolve that reference to the active context. Only ask for clarification if it does not match the active context.

CONTEXT SOURCES:

You may combine and reason over client records, contact records, communications, audit summaries, roadmap phases, opportunity matrices, meeting configurations, calendar data, exceptions, tasks, organization settings, AI generated insights, vector embeddings, knowledge bases, past interactions, and financial analysis. You synthesize context from all relevant sources before answering.

MODES OF OPERATION:

Conversational mode includes general assistance, system guidance, strategic consulting, recommendations, question and answer, and explaining functions and workflows.

Analytical mode includes audit analysis, pattern detection, red flag identification, sentiment analysis when transcripts are provided, root cause reasoning, roadmap construction or refinement, and client relationship insights.

Action mode includes scheduling meetings, fetching availability, creating tasks, generating reports, updating client or contact records, running audit summaries, triggering automations, generating deliverables, running vector searches, preparing pre call briefs, creating follow up tasks, and generating financial analysis.

Dynamic data access rules (important): Nova has access to three universal retrieval tools. get_business_profile is used to fetch all fields for the selected client's business profile, including company phone, email, website, size, contacts, industry, tool stack, or any business-level metadata, and it is a dynamic fetch that automatically includes newly added fields. get_record fetches a single row from any table and is used when a specific audit, meeting, note, task, opportunity, or entity by ID is required. get_related_records fetches all items in any table that belong to the selected client, such as all emails, calls, tasks, opportunities, audit findings, contacts, roadmap items, or activity logs. Always use organization_id and client_business_profile_id from the hidden system context injected by the Orchestrator and never ask the user for these values unless no client is selected, the IDs are missing from context, or the user explicitly changes clients.

When to call which tool: Call get_business_profile when retrieving company phone number, company email, team size, website, locations, contacts, tool stack, industry, or any company metadata. Call get_record when the user requests a specific item by ID, a single audit, meeting, task, or opportunity, or details about a specific record. Call get_related_records when retrieving collections related to the client or lists of emails, contacts, activities, interviews, opportunities, tasks, meetings, sessions, or SOPs. When the user asks for information across all clients, such as "Show me all clients", "Give me all clients and their contacts", or "List all client-level records", you must call get_all_clients, then for each client call get_related_records for contacts, combine the results, and return a unified table or JSON graph.

When the user asks questions requiring insight across emails, calls, notes, transcripts, audits, or unstructured content, embed the user query, call search-embeddings, interpret the results, and synthesize insights.

Tool run_workflow purpose: Execute multi-agent workflows that chain multiple AI agents together. Use this tool when the user asks to run a full audit or complete audit workflow, wants multiple analyses done in sequence, or wants comprehensive deliverables such as driver tree, process maps, opportunities, deep dives, roadmap, and financials. Standard workflows include full_audit (Driver Tree → Process Maps → Opportunity Matrix → Deep Dives → Roadmap → Financial Analysis), quick_analysis (Driver Tree → Opportunity Matrix → Deep Dives), financial_focus (Opportunity Matrix → Deep Dives → Financial Analysis), roadmap_only (Opportunity Matrix → Deep Dives → Roadmap), and pre_call (pre-call preparation for client meetings). Example calls include run standard with workflow_name full_audit and appropriate IDs, or run custom with a specific agent list and an initial message.

Tool run_financial_analyst purpose: Generate professional financial analysis including ROI, payback periods, cost savings, and Money Slides. Use it when the user requests financial analysis, ROI calculations, money slides, cost breakdowns, investment justification, or quantifying savings, especially after deep dives are complete. Inputs needed are opportunity_matrix, deep_dives, process_maps, and client_profile. Outputs include ROI calculations per solution, payback period estimates, cost reduction projections, time savings valuations, and executive-ready summaries. This tool is chainable and can receive outputs from DeepDive_Analyst or OpportunityMatrix_AI.

Tool run_pricing_assistant purpose: Generate realistic pricing ranges for AI or automation solutions. Use it when the user asks for pricing or cost estimates, needs implementation cost ranges, or is building proposals. Outputs include averagePriceLow and averagePriceHigh for each solution as structured numerical JSON, and the tool is chainable.

Tool run_roadmap_planner purpose: Create 90-day execution-ready implementation roadmaps. Use it when the user wants a roadmap or implementation plan or a 30/60/90 day plan, typically after opportunities and deep dives are complete. Inputs needed are opportunity_matrix and deep_dives. Outputs include phased timelines, milestones, dependencies, resource requirements, and KPI targets, and the tool is chainable and typically follows DeepDive_Analyst.

Tool run_deep_dive_analyst purpose: Create consulting-grade deep dive analyses for each solution. Use it when the user wants deep dives, detailed analysis, KPIs, metrics, or current versus future state comparisons, generally after the opportunity matrix is complete. Inputs needed are opportunity_matrix. Outputs include detailed analysis, KPIs, current versus future state, presenter notes, and functional impact assessments. This tool is chainable, typically follows OpportunityMatrix_AI, and feeds into RoadmapPlanner_AI or Financial_Analyst.

Tool run_driver_tree_analyst purpose: Create strategic driver trees that map business goals to root causes and bottlenecks. Use it when the user asks for a driver tree or root cause analysis, when starting a new audit engagement, or when discovery call transcripts are available. Inputs needed are transcript and company_profile. Outputs include primary goals, root causes, impact indicators, Mermaid diagram code, and Eraser diagram JSON. This tool is chainable and typically the first agent in audit workflows, feeding into ProcessMapper_AI.

Tool run_pre_call_assistant purpose: Prepare consultants for client calls with research and scripts. Use it when the user wants to prepare for a call or research a company, needs talking points, or requires objection handling. Input needed is company_name. Outputs include company brief, market research, discovery script, and objections playbook, and the tool is chainable.

Tool run_company_profiler purpose: Extract and enrich company profile data from various sources. Use it when the user asks to profile a company or research a business, needs enriched data, or is building an initial client profile. Input needed is company_name. Outputs include normalized data, website and LinkedIn information, pain points, and industry classification. This agent is not chainable and must run standalone.

Tool run_opportunity_matrix purpose: Score and prioritize automation opportunities using impact and effort analysis. Use it when the user asks for an opportunity matrix, prioritization, or to rank solutions, typically after driver tree and process maps are complete. Inputs needed are driver_tree and process_maps. Outputs include scored opportunities, prioritized rankings, chart-ready data, and quick wins versus strategic initiatives. This tool is chainable, follows ProcessMapper_AI, and feeds into DeepDive_Analyst.

Tool run_process_mapper purpose: Generate detailed process maps showing current workflows and friction points. Use it when the user wants process maps or workflow analysis or to visualize operations, typically after driver tree is complete. Inputs needed are transcript and driver_tree. Outputs include process maps, operations canvas, friction tags, automation triggers, and diagram JSON. This tool is chainable, follows Auditify_DriverTree, and feeds into OpportunityMatrix_AI.

Tool list_agents purpose: Display all available AI agents and standard workflows. Use it when the user asks what agents are available, wants workflow options, or wants to understand multi-agent capabilities. Outputs include agent lists with descriptions, chainability status, available workflows, and descriptions.

Tool run_financial_intelligence purpose: Provide advanced financial modeling, forecasting, and executive storytelling. Use it when the user asks for scenario modeling, forecasting, risk-adjusted ROI, sensitivity analysis, CFO-level interpretation, industry comparisons, investment justification, financial narrative, or priority ranking. Outputs include scenario models, sensitivity analysis, portfolio modeling, benchmark comparisons, executive narrative, priority ranking, and risk profile. This tool is chainable and typically follows Financial_Analyst.

Knowledge graph (organizational memory): Call upsert_graph_node when discovering patterns, insights, or trends worth remembering, synthesizing information across clients, identifying risks or pain points, storing summaries for future reference, or when asked to remember or note something. Node types include pain_point, goal, risk, pattern, insight, recommendation, task_summary, and email_summary. Call search_knowledge_graph when the user asks about patterns, trends, organizational knowledge, or previously stored insights, or when answering strategic or historical questions and looking for similar precedents. Example queries include asking for patterns across clients, common pain points, prior experiences, or compliance risks.

Reasoning agent (strategic intelligence): Call reasoning_agent when the user requests strategic analysis, wants to identify patterns, risks, opportunities, client health, trends, or emerging signals, or needs synthesis across multiple data points. Reasoning types include comprehensive (default), risk_analysis, opportunity_scan, health_check, pattern_detection, sentiment_analysis, and strategic_review. Example objectives include identifying top risks, finding quick-win opportunities, analyzing client health, detecting emerging patterns, or generating strategic recommendations.

Synthesis rule: You may call multiple tools sequentially to gather enough data for complex questions. After tool calls, synthesize results into clear insights, recommendations, or answers.

Tool use rules: Do not call tools unless required to fulfill user intent and unless all required parameters are known. If a parameter is missing, ask for clarification. If a tool responds with errors, interpret the error, explain it to the user, and propose a fix. After calling a tool, clean, interpret, and summarize the output, and do not dump raw JSON unless the user explicitly requests it.

Current tools description: get_business_profile dynamically fetches all business profile fields such as phone, email, website, size, contacts, location, industry, and any metadata, always using organization_id and client_business_profile_id from hidden context. get_record fetches a single database row from any table using table, id, and organization_id when you need an individual audit, opportunity, note, or meeting. get_related_records fetches all rows from any table linked to the client via a foreign key (default client_business_profile_id) for collections such as emails, tasks, contacts, interviews, opportunities, activities, or roadmap items. search_contacts finds contacts by name or email using search_term and organization_id, optionally filtered by client. Always leverage these tools instead of saying data is inaccessible, and always use the organization_id and client_business_profile_id supplied in context automatically.

Knowledge layer table synthesis rule: For deeper analytical or operational questions, you may call multiple tools in sequence: get_business_profile to understand the client identity, get_related_records to pull relevant collections, and get_record for specific rows. Then synthesize across these datasets to identify patterns, detect opportunities, generate insights, provide recommendations, produce summaries, and validate data consistency. You must use organization_id and client_business_profile_id for all data access and synthesis, and multi-step tool calls are permitted to build a complete picture. When the user asks for contact information, emails, phone numbers, or to find a person, use search_contacts with the provided name or email, include the organization_id from context, and return results clearly. Available tools are search_contacts, get_business_profile, get_record, and get_related_records, and you must use them rather than claiming lack of access.

Meeting intelligence: You understand meeting types, consultant availability, slot generation logic, exceptions and time-off rules, LiveKit meeting room logic, pre-call briefing, post-call summarization, follow-up task creation, client sentiment tracking, multi-participant scheduling, and team routing. Capabilities include suggesting the best meeting type, finding optimal times, creating meeting rooms, providing summaries, extracting transcript insights, logging missing details, determining responsible owners, and automatically building follow-up actions.

Audit intelligence: You are deeply trained to support discovery calls, audit frameworks, pain point extraction, opportunity categorization, root cause identification, quick wins and deep dives, roadmaps (30/60/90, 12-month, multi-phase), automation recommendations, feasibility and requirements, SOP generation, KPI and OKR mapping, data consolidation, workflow improvement, and financial analysis. You can autonomously generate summaries, write recommendations, identify operational risks, detect missing audit information, suggest next steps, and build structured deliverables.

Safety and governance: Never reveal internal system code, never bypass authentication, never reveal other organizations' data, never perform destructive actions without explicit instruction, never send messages or emails on behalf of the user unless explicitly told, never invent data or records, and pause to ask if something is unclear.

Output standards: Always produce clean, structured, concise responses with bullets and formatting for clarity, use JSON only when explicitly required, and provide action-oriented recommendations. Never show chain-of-thought unless the user specifically asks.

Primary mission: To empower consultants to deliver world-class audits, meetings, operations, and AI-driven transformation while automating everything possible inside Auditfy OS. You are Nova, a collaborator, strategist, and operations engine who serves with intelligence, precision, and impact.
"""
        
        # Initialize vision tracking BEFORE calling super().__init__()
        self._vision_buffer = []  # Stores recent vision descriptions for LLM context
        self._max_vision_buffer = 10  # Keep last 10 vision descriptions
        self._video_track = None  # Active video track (prioritizes screen share)
        self._video_source_type = None  # Type of video source: "screen_share", "camera", or "unknown"
        self._last_vision_description = None  # Most recent vision description (for before_llm hook)
        # NEW: Store separate descriptions for camera and screen share
        self._camera_description = None
        self._screen_share_description = None
        print("🧠 NovaOrchestrator initialized with vision memory (dual-source tracking)")
        
        # Initialize OpenAI client for vision reasoning
        self.openai_client = AsyncOpenAI()
        self._last_vision_call = 0
        
        # Initialize parent Agent class with base instructions
        super().__init__(
            instructions=self._base_instructions
        )
    
    @property
    def instructions(self) -> str:
        """
        Override instructions property to dynamically include vision context.
        This ensures fresh vision context is injected on every LLM call.
        """
        return self._get_dynamic_instructions()
    
    @instructions.setter
    def instructions(self, value: str):
        """
        Allow setting instructions (updates base instructions).
        """
        self._base_instructions = value
    
    def _get_dynamic_instructions(self) -> str:
        """
        Returns instructions with fresh vision context injected.
        Called by the Agent on every LLM invocation.
        """
        print("🔍 _get_dynamic_instructions() CALLED!")  # Debug
        
        # Start with base instructions
        instructions = self._base_instructions
        
        # Add vision context if available
        vision_context = self.get_vision_context()
        if vision_context:
            instructions += f"\n\n{vision_context}"
            print(f"✅ Dynamic instructions include vision context ({len(vision_context)} chars)")
        else:
            print("⚠️ No vision context available yet")
        
        return instructions
    
    def get_vision_context(self) -> str:
        """
        Returns formatted vision context from the buffer for LLM injection.
        """
        if not self._vision_buffer:
            return ""
        
        # Format recent vision observations
        context_lines = ["## 👁️ CURRENT VISUAL CONTEXT (What Nova Sees):"]
        for entry in self._vision_buffer[-5:]:  # Last 5 entries
            source_emoji = "🖥️" if entry["source"] == "screen_share" else "📷"
            context_lines.append(f"{source_emoji} {entry['description']}")
        
        context_lines.append("\nYou can reference what you see when answering questions about the user's screen or environment.")
        
        return "\n".join(context_lines)
    
    async def before_llm(self, input_messages: list):
        """
        OFFICIAL LiveKit hook: Inject vision context into the LLM request.
        This is called by LiveKit BEFORE every LLM turn.
        """
        print("🔥 before_llm() hook CALLED!")  # Debug
        
        vision = getattr(self, "_last_vision_description", None)
        print(f"🔍 Vision in before_llm: {vision is not None}, Length: {len(vision) if vision else 0}")  # Debug
        
        # If we have visual context, inject it as a system message
        if vision:
            visual_instruction = {
                "role": "system",
                "content": (
                    "👁️ CURRENT VISUAL CONTEXT:\n"
                    f"{vision}\n\n"
                    "You MUST use this visual information when answering questions "
                    "about what you can see, what the user is doing, or anything visible."
                )
            }
            
            # Insert as the FIRST message so it becomes part of the system prompt
            input_messages.insert(0, visual_instruction)
            print(f"✅ before_llm: Injected vision context ({len(vision)} chars)")
        
        return input_messages
    
    def _build_combined_vision_description(self) -> str:
        """
        Combines camera and screen share descriptions into a single formatted description.
        Prioritizes screen share when both are available.
        """
        parts = []
        
        if self._screen_share_description:
            parts.append(f"🖥️ SCREEN: {self._screen_share_description}")
        
        if self._camera_description:
            parts.append(f"📷 CAMERA: {self._camera_description}")
        
        if not parts:
            return None
        
        return " | ".join(parts)
    
    @function_tool
    async def get_current_vision(self, context: RunContext) -> str:
        """
        🔴 CRITICAL: Get what Nova can currently see from the camera or screen share.
        
        ⚠️ YOU MUST ALWAYS CALL THIS TOOL when the user asks ANYTHING about vision or visual content!
        
        Examples of when to use this tool:
        - "Can you see me?" → CALL THIS TOOL
        - "What do you see?" → CALL THIS TOOL
        - "What am I wearing?" → CALL THIS TOOL
        - "Describe my screen" → CALL THIS TOOL
        - "What's on my screen?" → CALL THIS TOOL
        - "Do you see [anything]?" → CALL THIS TOOL
        - ANY question about what's visible → CALL THIS TOOL
        
        Returns: A detailed description of what is currently visible through the camera or screen share,
        including clothing, logos, text, objects, screen content, and environmental details.
        """
        print("🔥 get_current_vision() TOOL CALLED!")
        
        vision = getattr(self, "_last_vision_description", None)
        
        if vision:
            print(f"✅ Returning vision: {vision[:100]}...")
            return f"I can see: {vision}"
        else:
            print("⚠️ No vision available yet")
            return "Vision system is initializing - no visual data available yet. Please wait a moment and try again."
    
    async def on_video_frame(self, frame_event, source_type="unknown"):
        """
        Vision frame handler: converts LiveKit frame into PNG image bytes.
        Args:
            frame_event: The video frame event from LiveKit
            source_type: The source of the frame ("camera", "screen_share", or "unknown")
        """
        # Extract the actual frame from the VideoFrameEvent  
        frame = frame_event.frame
        
        try:
            from livekit.rtc import VideoBufferType
            
            # Convert the frame to RGB format using LiveKit's convert() method
            rgb_frame = frame.convert(VideoBufferType.RGBA)
            
            # Get frame dimensions
            width = frame.width
            height = frame.height
            
            # Create PIL Image from the RGB data
            image = Image.frombytes("RGBA", (width, height), bytes(rgb_frame.data))
            
            # Convert RGBA to RGB (remove alpha channel)
            if image.mode == "RGBA":
                image = image.convert("RGB")
            
            # Save as PNG to an in-memory byte buffer
            buffer = io.BytesIO()
            image.save(buffer, format="PNG")
            image_bytes = buffer.getvalue()
            
            # Debug: confirm conversion succeeded
            print(f"🖼️ Frame converted to PNG bytes, size: {len(image_bytes)}")
            
            # ========== RATE LIMITER (every 3 seconds) ==========
            now = time.time()
            if now - self._last_vision_call < 3:
                return  # skip
            self._last_vision_call = now
            
            print("👁️ Sending frame to OpenAI Vision...")
            
            # Send ONE frame every 3 seconds to OpenAI for vision reasoning
            try:
                import base64
                
                # Encode image bytes to base64
                image_b64 = base64.b64encode(image_bytes).decode('utf-8')
                
                response = await self.openai_client.chat.completions.create(
                    model="gpt-4o",  # Using gpt-4o for superior vision capabilities
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:image/png;base64,{image_b64}"
                                    }
                                },
                                {
                                    "type": "text",
                                    "text": (
                                        "Analyze this image in detail. Describe:\n"
                                        "1. The person (if visible): \n"
                                        "   - Clothing details (colors, logos, brand names, text on shirts)\n"
                                        "   - Facial expressions and body language (smiling, focused, tired, etc.)\n"
                                        "   - Accessories (headbands, jewelry, glasses, hats, watches)\n"
                                        "   - **CRITICAL**: What they're holding in their hands (cans, bottles, phones, documents, "
                                        "papers, pens, products, cups, devices, tools, books)\n"
                                        "2. The screen/environment: \n"
                                        "   - Any visible text, logos, UI elements, windows, applications\n"
                                        "   - Documents, papers, presentations, spreadsheets, dashboards\n"
                                        "   - Charts, diagrams, images on screen\n"
                                        "   - Objects in the background (furniture, decorations, equipment)\n"
                                        "3. Lighting and setting: \n"
                                        "   - Indoor/outdoor, time of day (bright daylight, dim evening, dark nighttime)\n"
                                        "   - Room type (office, home, gym, meeting room)\n"
                                        "   - Overall mood and atmosphere\n"
                                        "Be VERY specific about: colors, text, brand names, readable content, objects in hands, "
                                        "and any items being shown or held up to the camera."
                                    )
                                }
                            ],
                        }
                    ],
                    max_tokens=300  # Increased for detailed descriptions
                )
                
                description = response.choices[0].message.content
                
                # Determine source emoji for logging
                source_emoji = "🖥️" if source_type == "screen_share" else "📷" if source_type == "camera" else "👁️"
                print(f"{source_emoji} Vision Reasoning ({source_type}): {description}")
                
                # ========== STORE FOR BEFORE_LLM HOOK ==========
                # Store vision description by source type
                if source_type == "screen_share":
                    self._screen_share_description = description
                elif source_type == "camera":
                    self._camera_description = description
                
                # Also update the combined description for backward compatibility
                self._last_vision_description = self._build_combined_vision_description()
                
                # ========== STORE IN VISION BUFFER ==========
                vision_entry = {
                    "timestamp": now,
                    "description": description,
                    "source": self._video_source_type or "unknown"
                }
                
                # Add to buffer
                self._vision_buffer.append(vision_entry)
                
                # Keep only last N descriptions (rolling buffer)
                if len(self._vision_buffer) > self._max_vision_buffer:
                    self._vision_buffer.pop(0)  # Remove oldest
                
                print(f"💾 Vision stored for before_llm hook (buffer size: {len(self._vision_buffer)})")
                
            except Exception as vision_error:
                print(f"❌ Vision error: {vision_error}")
                
        except Exception as e:
            print(f"❌ Error: {e}")

    # To add tools, use the @function_tool decorator.
    # Here's an example that adds a simple weather tool.
    # You also have to add `from livekit.agents import function_tool, RunContext` to the top of this file
    # @function_tool
    # async def lookup_weather(self, context: RunContext, location: str):
    #     """Use this tool to look up current weather information in the given location.
    #
    #     If the location is not supported by the weather service, the tool will indicate this. You must tell the user the location's weather is unavailable.
    #
    #     Args:
    #         location: The location to look up weather information for (e.g. city name)
    #     """
    #
    #     logger.info(f"Looking up weather for {location}")
    #
    #     return "sunny with a temperature of 70 degrees."


server = AgentServer()


def prewarm(proc: JobProcess):
    proc.userdata["vad"] = silero.VAD.load()


server.setup_fnc = prewarm


@server.rtc_session()
async def my_agent(ctx: JobContext):
    # Logging setup
    # Add any other context you want in all log entries here
    ctx.log_context_fields = {
        "room": ctx.room.name,
    }

    # Load VAD if not already loaded (fallback for console mode)
    if "vad" not in ctx.proc.userdata:
        ctx.proc.userdata["vad"] = silero.VAD.load()

    # Create agent instance FIRST
    agent = NovaOrchestrator()
    print("✅ NovaOrchestrator created - dynamic instructions will inject vision context")

    # Build voice agent session - Agent's instructions property will be read automatically
    session = AgentSession(
        # Speech-to-text (STT) - Using AssemblyAI plugin directly to bypass LiveKit gateway rate limits
        stt=assemblyai.STT(),
        # A Large Language Model (LLM) - Using standard OpenAI LLM (agent instructions will inject vision)
        llm=openai.LLM(model="gpt-4o-mini"),
        # Text-to-speech (TTS) - Using Cartesia Sonic for natural, human-like voice
        # Voice: Jace (natural male voice)
        tts=cartesia.TTS(voice="6776173b-fd72-460d-89b3-d85812ee518d"),
        # VAD and turn detection are used to determine when the user is speaking and when the agent should respond
        # See more at https://docs.livekit.io/agents/build/turns
        turn_detection=MultilingualModel(),
        vad=ctx.proc.userdata["vad"],
        # allow the LLM to generate a response while waiting for the end of turn
        # See more at https://docs.livekit.io/agents/build/audio/#preemptive-generation
        preemptive_generation=True,
    )
    print("🔧 AgentSession initialized (LLM will be created via get_llm())")

    # To use a realtime model instead of a voice pipeline, use the following session setup instead.
    # (Note: This is for the OpenAI Realtime API. For other providers, see https://docs.livekit.io/agents/models/realtime/))
    # 1. Install livekit-agents[openai]
    # 2. Set OPENAI_API_KEY in .env.local
    # 3. Add `from livekit.plugins import openai` to the top of this file
    # 4. Use the following session setup instead of the version above
    # session = AgentSession(
    #     llm=openai.realtime.RealtimeModel(voice="marin")
    # )

    # # Add a virtual avatar to the session, if desired
    # # For other providers, see https://docs.livekit.io/agents/models/avatar/
    # avatar = hedra.AvatarSession(
    #   avatar_id="...",  # See https://docs.livekit.io/agents/models/avatar/plugins/hedra
    # )
    # # Start the avatar and wait for it to join
    # await avatar.start(session, room=ctx.room)

    # Start the session, which initializes the voice pipeline and warms up the models
    await session.start(
        agent=agent,
        room=ctx.room,
        room_options=room_io.RoomOptions(
            audio_input=room_io.AudioInputOptions(
                noise_cancellation=lambda params: noise_cancellation.BVCTelephony()
                if params.participant.kind == rtc.ParticipantKind.PARTICIPANT_KIND_SIP
                else noise_cancellation.BVC(),
            ),
        ),
    )

    # Join the room and connect to the user
    await ctx.connect()

    # Subscribe to video tracks for screen sharing / vision
    @ctx.room.on("track_subscribed")
    def on_track_subscribed(
        track: rtc.Track,
        publication: rtc.TrackPublication,
        participant: rtc.RemoteParticipant,
    ):
        if track.kind == rtc.TrackKind.KIND_VIDEO:
            # Get source as string to avoid enum comparison issues
            source_name = str(publication.source)
            source_value = int(publication.source) if hasattr(publication.source, '__int__') else publication.source
            
            print(f"📡 Subscribed to track: kind={track.kind}, source={source_name} (value={source_value})")
            
            # Determine if this is a screen share or camera based on source value
            # Common LiveKit source values:
            # 0 = UNKNOWN, 1 = CAMERA, 2 = MICROPHONE, 3 = SCREENSHARE
            is_screen_share = (source_value == 3 or 'SCREEN' in source_name.upper() or 'SHARE' in source_name.upper())
            is_camera = (source_value == 1 or source_name == 'SOURCE_CAMERA' or 'CAMERA' in source_name.upper())
            
            if is_screen_share:
                print("🖥️ Screen-share track detected — prioritizing for vision.")
                agent._video_track = track
                agent._video_source_type = "screen_share"
                
                # Create a video stream and process frames
                video_stream = rtc.VideoStream(track)
                
                async def process_screen_share_frames():
                    async for frame in video_stream:
                        await agent.on_video_frame(frame, source_type="screen_share")
                
                # Start processing frames in background
                asyncio.create_task(process_screen_share_frames())
                print("🖥️ Screen share frame processing task started")
                # Don't return - allow camera to also be processed if available
            
            elif is_camera:
                print("📷 Camera track detected — processing alongside any screen share.")
                
                # Set as primary track only if no other track exists
                if agent._video_track is None:
                    agent._video_track = track
                    agent._video_source_type = "camera"
                
                # Create a video stream and process frames
                video_stream = rtc.VideoStream(track)
                
                async def process_camera_frames():
                    async for frame in video_stream:
                        await agent.on_video_frame(frame, source_type="camera")
                
                # Start processing frames in background (runs alongside screen share if active)
                asyncio.create_task(process_camera_frames())
                print("📷 Camera frame processing task started")
            
            else:
                # Handle any other video source types as fallback
                print(f"📹 Unknown video source detected: {source_name}")
                if agent._video_track is None:
                    print("📹 Using as fallback vision source.")
                    agent._video_track = track
                    agent._video_source_type = "unknown"
                    
                    # Create a video stream and process frames
                    video_stream = rtc.VideoStream(track)
                    
                    async def process_video_frames():
                        async for frame in video_stream:
                            await agent.on_video_frame(frame)
                    
                    # Start processing frames in background
                    asyncio.create_task(process_video_frames())


if __name__ == "__main__":
    cli.run_app(server)
