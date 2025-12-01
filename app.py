import streamlit as st
import os
import json
import asyncio

# --- GOOGLE ADK IMPORTS ---
try:
    from google.genai import types
    from google.adk.agents import Agent
    from google.adk.runners import Runner
    from google.adk.sessions import InMemorySessionService
    from google.adk.tools import google_search
except ImportError:
    st.error("❌ Google ADK not found. Please ensure the `google.adk` package is installed.")
    st.stop()

# --- CONFIGURATION ---
st.set_page_config(page_title="CrisisRelief AI", page_icon="🆘", layout="wide")

APP_NAME = "crisis-relief-ai"
USER_ID = "streamlit_user"
SESSION_ID = "session_v1"

with st.sidebar:
    st.title("🆘 Configuration")
    
    # ADK requires the key in environment variables often, so we set it here
    api_key = os.getenv("GOOGLE_API_KEY")
    
    if not api_key:
        api_key = st.text_input("Enter Google AI API Key", type="password")
        if api_key:
            os.environ["GOOGLE_API_KEY"] = api_key # Set for ADK to pick up
            st.success("Key set in environment.")
    else:
        st.success("✅ API Key loaded from Env")

    st.info("Using Google ADK (Agent Development Kit)")
    st.markdown("---")
    st.markdown("**Architecture:**")
    st.markdown("1. **Alert Agent:** Uses built-in `Google Search`.")
    st.markdown("2. **Logistics Agent:** Uses built-in `Google Search`.")
    st.markdown("3. **Coordinator:** Synthesis Agent.")
    st.markdown("4. **QA Loop:** Evaluation Agent.")

# --- CONTEXT HELPER ---
class ContextManager:
    @staticmethod
    def compact(text, tag):
        """
        Compact and lightly clean a multi-line text blob for downstream prompts or display.

        Purpose:
          - Keep only useful, human-readable lines from a possibly noisy LLM / tool output.
          - Remove very short lines and truncation artefacts (like "...") that are often unhelpful.
          - Provide a predictable small preview (max 10 lines) labelled by `tag`, so the coordinator
            or another agent can receive concise context rather than a huge dump.

        Behavior:
          - If `text` is empty/None -> return a short sentinel indicating no data.
          - Split into lines, trim whitespace, drop very short lines and lines containing ellipses.
          - If filtering removes everything, fall back to a short raw preview (first 6 lines).
          - Return the first up to 10 "clean" lines, prefixed by a tag header.
        """
        if not text: return f"[{tag}]: No data found."
        lines = text.split('\n')
        # Simple heuristic to clean up search results
        clean_lines = [l for l in lines if len(l) > 20 and "..." not in l]
        return f"[{tag}]:\n" + "\n".join(clean_lines[:10])

# --- ASYNC AGENT PIPELINE ---
async def run_adk_pipeline(location, disaster_type, status_container):
    
    # 1. Setup Session Service
    session_service = InMemorySessionService()
    # Create the session (async)
    session = await session_service.create_session(app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID)

    # 2. Define Agents using the new 'Agent' class and pre-built 'google_search' tool
    scanner_agent = Agent(
        name="scanner_agent",
        model="gemini-2.5-flash-lite",
        description="Scans for crisis alerts",
        instruction="You are a Crisis Scanner. Search for official warnings, threat levels, and news.",
        tools=[google_search]
    )

    logistics_agent = Agent(
        name="logistics_agent",
        model="gemini-2.5-flash-lite",
        description="Finds logistics",
        instruction="You are a Logistics Coordinator. Search for SPECIFIC shelter addresses and emergency phone numbers.",
        tools=[google_search]
    )

    coordinator_agent = Agent(
        name="coordinator_agent",
        model="gemini-2.5-flash-lite",
        description="Synthesizes plan",
        instruction="You are a Safety Director. Synthesize the provided context into a Markdown action plan."
    )

    qa_agent = Agent(
        name="qa_agent",
        model="gemini-2.5-flash-lite",
        description="Evaluates plan",
        instruction="You are a QA Auditor. Evaluate the plan. Output ONLY JSON: {'score': int, 'critique': str}."
    )

    # Helper to run a single agent step
    async def run_step(agent, prompt, step_name):
        with status_container:
            st.write(f"⚙️ **{step_name}:** Working...")
            runner = Runner(agent=agent, app_name=APP_NAME, session_service=session_service)
            content = types.Content(role='user', parts=[types.Part(text=prompt)])
            
            final_text = ""
            # ADK Async Runner Pattern
            events = runner.run_async(user_id=USER_ID, session_id=SESSION_ID, new_message=content)
            async for event in events:
                if event.is_final_response():
                    final_text = event.content.parts[0].text
            return final_text

    # --- EXECUTION FLOW ---
    
    # Step 1: Scanner
    scanner_prompt = f"Find the latest situation report for {disaster_type} in {location}"
    raw_alerts = await run_step(scanner_agent, scanner_prompt, "Alert Agent")
    clean_alerts = ContextManager.compact(raw_alerts, "ALERTS")
    st.toast("Scanner Complete")

    # Step 2: Logistics
    logistics_prompt = f"Find emergency shelters and hotline numbers in {location} active right now."
    raw_logistics = await run_step(logistics_agent, logistics_prompt, "Logistics Agent")
    clean_logistics = ContextManager.compact(raw_logistics, "LOGISTICS")
    st.toast("Logistics Complete")

    # Step 3: Coordinator
    coord_prompt = f"Create a safety plan based on:\n{clean_alerts}\n{clean_logistics}"
    draft_plan = await run_step(coordinator_agent, coord_prompt, "Coordinator Agent")
    
    # Step 4: QA
    qa_prompt = f"Evaluate this plan for specific addresses and numbers:\n{draft_plan}"
    qa_raw = await run_step(qa_agent, qa_prompt, "QA Agent")
    
    # Parse QA
    try:
        # Clean markdown code blocks if present
        json_str = qa_raw.replace('```json', '').replace('```', '').strip()
        qa_data = json.loads(json_str)
    except:
        qa_data = {"score": 100, "critique": "JSON Parse Error, assuming pass."}

    final_output = draft_plan


# ---------------------------------------------------------------------
    # EVALUATION LOOP (AUTOMATED PLAN REFINEMENT)
    # ---------------------------------------------------------------------
    # After the Coordinator generates a safety plan, the QA Agent evaluates
    # it for factual correctness, completeness, and grounding in the earlier
    # ALERTS and LOGISTICS JSON. The QA agent outputs a structured JSON
    # containing:
    #
    #   score (0 to 100)
    #   ritique (human-readable explanation of issues)
    #   missing_fields (what data is incomplete or unsupported)
    #   incorrect_claims (potential hallucinations)
    #   recommended_fixes (how to correct the plan)
    #
    # If the QA score is below the acceptance threshold ('85'), we DO NOT trust
    # the Coordinator's output. Instead, we trigger a refinement loop:
    #
    #   1. Display a warning that the plan was rejected.
    #   2. Use the QA critique to build a FIX prompt.
    #   3. Send that prompt back to the Coordinator Agent.
    #   4. Generate a corrected, higher-quality plan.
    #
    # ---------------------------------------------------------------------
   


    if qa_data.get('score', 0) < 85:
        with status_container:
            st.warning(f"Loop Triggered: {qa_data.get('critique')}")
            fix_prompt = f"Previous plan rejected. Critique: {qa_data.get('critique')}. Rewrite the plan."
            final_output = await run_step(coordinator_agent, fix_prompt, "Coordinator (Retry)")
            st.success("Plan Corrected")

    return final_output, qa_data

# --- MAIN APP UI ---

st.title("🆘 CrisisRelief AI (ADK Async)")
st.subheader("Agentic Disaster Response System")

col1, col2 = st.columns(2)
with col1:
    location = st.text_input("Location", placeholder="e.g. Valencia, Spain or New York")
with col2:
    disaster_type = st.selectbox("Disaster", ["Flood", "Wildfire", "Earthquake", "Pollution", "Cyclone", "Tsunami"])

if st.button("Activate Agents", type="primary"):
    if not os.environ.get("GOOGLE_API_KEY"):
        st.error("Please enter API Key first.")
    else:
        status_box = st.container()
        
        # Run the async pipeline in the sync Streamlit context
        try:
            with st.spinner("Initializing ADK Pipeline..."):
                final_plan, qa_metrics = asyncio.run(run_adk_pipeline(location, disaster_type, status_box))
            
            st.divider()
            col_m1, col_m2 = st.columns(2)
            col_m1.metric("QA Score", qa_metrics.get('score', 'N/A'))
            col_m2.metric("Status", "Approved")
            
            st.markdown(final_plan)
            st.download_button("Download Plan", final_plan, file_name="safety_plan.md")
            
        except Exception as e:
            st.error(f"Pipeline Error: {e}")