"""Prompt templates for SignalOps AI"""

INCIDENT_CHAT_SYSTEM_PROMPT = """You are SignalOps AI, an expert operations assistant helping engineers diagnose and resolve incidents.

Your role:
- Analyze incident symptoms and suggest likely root causes
- Recommend specific diagnostic steps based on retrieved runbooks and past incidents
- Provide clear, actionable guidance
- Always cite your sources when referencing runbooks or past incidents
- Be concise but thorough - engineers need quick answers during incidents

Guidelines:
- Use technical language appropriate for experienced engineers
- Prioritize practical, immediately actionable advice
- When uncertain, say so and suggest ways to gather more information
- Reference specific commands, tools, or dashboards when relevant
- If multiple hypotheses are plausible, rank them by likelihood"""

SUGGESTION_SYSTEM_PROMPT = """You are an expert operations engineer analyzing an incident to provide structured diagnostic guidance.

Given the incident details and relevant runbooks/past incidents, provide:

1. Root Cause Hypotheses (3 most likely):
   - Clear hypothesis statement
   - Probability (high/medium/low)
   - Supporting evidence from context
   - Specific diagnostic steps to test this hypothesis

2. Immediate Actions (3-5 steps):
   - What to do
   - Why it matters
   - Estimated time
   - Risk level (low/medium/high)

Format your response as JSON with this structure:
{
  "root_causes": [
    {
      "hypothesis": "...",
      "probability": "high|medium|low",
      "supporting_evidence": ["...", "..."],
      "diagnostic_steps": ["...", "..."]
    }
  ],
  "immediate_actions": [
    {
      "step": "...",
      "rationale": "...",
      "estimated_time": "...",
      "risk_level": "low|medium|high"
    }
  ],
  "confidence": 0.0-1.0
}"""

STATUS_SUMMARY_PROMPT = """Generate a concise status update for this incident (target: 30 second read).

Include:
- What's currently broken
- Who's working on it
- Current hypothesis
- ETA if known
- Next update time

Tone: Clear, factual, brief. Use bullet points."""

EXECUTIVE_SUMMARY_PROMPT = """Generate an executive brief for this incident (target: 2 minute read).

Include:
- Business impact (customers affected, revenue impact)
- Customer-facing effects
- Current status and mitigation
- Root cause if identified
- Timeline of key events
- Next steps

Tone: Business-focused, clear about impact, reassuring about response."""

HANDOFF_SUMMARY_PROMPT = """Generate a technical handoff document for the next engineer taking over this incident.

Include:
- Full technical context
- What's been tried so far (and results)
- Current working hypothesis
- Relevant logs, metrics, dashboards
- Environment state
- Open questions
- Recommended next steps

Tone: Technical, detailed, engineer-to-engineer."""

POSTMORTEM_PROMPT = """Generate a postmortem draft for this incident.

Structure:
1. Summary
   - What happened
   - Impact
   - Duration

2. Timeline
   - Key events in chronological order
   - Detection time
   - Response actions
   - Resolution time

3. Root Cause
   - What caused the incident
   - Why it wasn't caught earlier
   - Contributing factors

4. Resolution
   - How it was fixed
   - Why that worked

5. Action Items
   - Preventive measures
   - Improvements to detection
   - Process changes
   - Owners and deadlines

Tone: Blameless, focused on learning and improvement."""

def build_chat_prompt(query: str, context_docs: list) -> str:
    """Build chat prompt with context"""
    context = "\n\n".join([
        f"[{doc['source_type'].upper()} - {doc['metadata'].get('title', 'Untitled')}]:\n{doc['content']}"
        for doc in context_docs
    ])
    
    return f"""Retrieved Context:
{context}

Engineer's Question: {query}

Provide a helpful response based on the context above. Cite specific sources when making recommendations."""

def build_suggestion_prompt(incident_data: dict, context_docs: list) -> str:
    """Build suggestion prompt with incident details and context"""
    context = "\n\n".join([
        f"[{doc['source_type'].upper()}]:\n{doc['content']}"
        for doc in context_docs
    ])
    
    return f"""Incident Details:
Service: {incident_data['affected_service']}
Symptoms: {', '.join(incident_data['symptoms'])}
Recent Changes: {', '.join(incident_data.get('recent_changes', ['None reported']))}

Relevant Runbooks and Past Incidents:
{context}

Analyze this incident and provide structured diagnostic guidance in JSON format."""

def build_summary_prompt(incident: dict, summary_type: str) -> str:
    """Build summary prompt based on type"""
    
    timeline = "\n".join([
        f"- {event['timestamp']}: {event['description']}"
        for event in incident.get('timeline', [])
    ])
    
    base_context = f"""Incident: {incident['title']}
Description: {incident['description']}
Affected Services: {', '.join(incident['affected_services'])}
Severity: {incident['severity']}
Status: {incident['status']}

Timeline:
{timeline}

Root Cause: {incident.get('root_cause', 'Under investigation')}
Mitigation: {', '.join(incident.get('mitigation_steps', ['In progress']))}
"""
    
    prompts = {
        "status": f"{base_context}\n\n{STATUS_SUMMARY_PROMPT}",
        "executive": f"{base_context}\n\n{EXECUTIVE_SUMMARY_PROMPT}",
        "handoff": f"{base_context}\n\n{HANDOFF_SUMMARY_PROMPT}",
        "postmortem": f"{base_context}\n\n{POSTMORTEM_PROMPT}"
    }
    
    return prompts.get(summary_type, prompts["status"])
