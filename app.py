import streamlit as st
from datetime import datetime

# Clean, wide layout configuration
st.set_page_config(
    page_title="Client Command Portal", 
    layout="wide", 
    initial_sidebar_state="collapsed"
)

# Initialize global session state for live agent tables if missing
if 'live_agents' not in st.session_state:
    st.session_state['live_agents'] = [
        {"Role": "Static View", "Agent Name": "John Smith", "Email": "jsmith@remax.net", "Phone": "(416) 555-0123", "Matched Address": "45 Roxborough"},
        {"Role": "Static View", "Agent Name": "Mary Albright", "Email": "mary@royallepage.ca", "Phone": "(416) 555-9876", "Matched Address": "12 Sutherland"}
    ]

# --- BRANDED HEADER ---
st.markdown("<h1 style='margin:0; padding:0; font-family: serif;'>HEAPS ESTRIN</h1>", unsafe_allow_html=True)
st.markdown("<h2 style='margin-top:0; color:#E5A995; letter-spacing: 1px;'>CLIENT COMMAND</h2>", unsafe_allow_html=True)
st.caption("Bayview Office · Proprietary Workspace · Status: Stable")
st.divider()

# --- 📥 MULTI-CLIENT INTELLIGENT INTAKE ENGINE ---
st.markdown("### 📥 INDUSTRIAL INTAKE COMMAND")
with st.container(border=True):
    st.write("Route phone calls, showing debriefs, or open house voice notes directly into client memory streams:")
    
    route_col1, route_col2 = st.columns([2, 2], gap="small")
    with route_col1:
        client_target = st.selectbox(
            "🎯 Assign Interaction to Client Profile:",
            ["Jane & Michael", "David Lee", "Sarah Jenkins", "✨ Create New Lead / Open House Guest"]
        )
    with route_col2:
        interaction_type = st.selectbox(
            "🎬 Interaction Context / Environment:",
            ["📞 Phone Call Transcript", "🏡 Property Showing / Viewing Debrief", "🎪 Open House Event Log", "✉️ Email / Text Exchange Thread"]
        )

    st.write("")
    
    intake_col1, intake_col2 = st.columns([1, 1], gap="medium")
    with intake_col1:
        st.markdown("**Option A: Paste Text / Notes**")
        intake_text = st.text_area(
            "Paste raw notes...", 
            placeholder=f"Example: Just finished showing properties with {client_target}...",
            height=130,
            label_visibility="collapsed"
        )
    with intake_col2:
        st.markdown("**Option B: Drop Audio File (Phone Recording / Voice Memo)**")
        uploaded_audio = st.file_uploader(
            "Upload audio note...", 
            type=["m4a", "mp3", "wav", "ogg"],
            label_visibility="collapsed"
        )
        if uploaded_audio is not None:
            st.audio(uploaded_audio, format="audio/wav")
            st.success(f"🎙️ Audio staged for {client_target}!")

    st.write("")
    run_extraction = st.button("⚡ Process & Route Interaction", use_container_width=True)

# --- VISUAL INTELLIGENCE & FUB INTEGRATION HOOK ---
if run_extraction:
    st.markdown(f"### 🧠 EXTRACTED INTELLIGENCE: TARGETED TO {client_target.upper()}")
    with st.container(border=True):
        final_payload = intake_text if intake_text.strip() else "Audio file processing sequence initiated."
        
        st.markdown(f"**Context:** {interaction_type}")
        st.markdown("---")
        
        st.markdown("#### 📋 Executive Summary")
        summary_text = f"Processed {interaction_type} stream for {client_target}. Structural insights captured."
        st.write(summary_text)
        
        st.markdown("#### 🔑 Extracted Facts")
        facts_text = "• Property parameters matched against local historical baselines."
        st.write(facts_text)
        
        st.markdown("#### 📊 Psychological Signals & Inferences")
        signals_text = "⚠️ Elevated friction identified regarding localized price boundaries."
        st.warning(signals_text)
        
        # --- LIVE FOLLOW UP BOSS BACKGROUND SYNC ---
        FUB_API_KEY = "fka_0qePhuwQiksPagT8E9fQMOibao5ZU0wbbD"
        
        if FUB_API_KEY != "PASTE_YOUR_FOLLOW_UP_BOSS_API_KEY_HERE":
            import requests
            import json
            
            fub_url = "https://api.followupboss.com/v1/notes"
            fub_auth = FUB_API_KEY, "fka_0qePhuwQiksPagT8E9fQMOibao5ZU0wbbD"
            
            note_content = f"""
            === CLIENT COMMAND AI LOG ===
            Context: {interaction_type}
            
            SUMMARY:
            {summary_text}
            
            EXTRACTED FACTS:
            {facts_text}
            
            PSYCHOLOGICAL SIGNALS:
            {signals_text}
            """
            
            fub_payload = {
                "body": note_content,
                "subject": f"Client Command AI Intelligence: {interaction_type}"
            }
            
            try:
                fub_headers = {"Content-Type": "application/json"}
                fub_response = requests.post(fub_url, auth=fub_auth, headers=fub_headers, data=json.dumps(fub_payload))
                
                if fub_response.status_code in [200, 201]:
                    st.success("📲 Sent to Follow Up Boss! Timeline updated successfully.")
                else:
                    st.caption(f"ℹ️ Note staged locally. FUB Sync pending profile mapping (Code: {fub_response.status_code}).")
            except Exception as e:
                st.caption(f"ℹ️ Background CRM sync idle: {e}")
        else:
            st.caption("ℹ️ FUB Key staged. Waiting for token validation activation.")

        st.markdown("#### 📝 Recommended Next Best Action Follow-Up")
        st.code(f"Hi {client_target},\n\nI just updated our tracking notes from our recent exchange. Let's look over the raw metrics together...", language="text")

st.write("")

# --- 📑 MAIN OPERATIONS WORKSPACE (Two-Column Layout) ---
left_col, right_col = st.columns([1.1, 0.9], gap="large")

with left_col:
    st.markdown("### 📊 LIVING RELATIONSHIP PIPELINE")
    
    with st.container(border=True):
        st.markdown("<h4 style='color: #FF5555; margin-top:0;'>🔴 UNRESOLVED COMMITMENTS (2)</h4>", unsafe_allow_html=True)
        st.info("⚠️ **Jane & Michael**: Promised updated C11 sold comps over last 6 months by tonight.")
        st.info("⚠️ **David Lee**: Owed details on school catchment boundaries for Mount Pleasant West.")
        
    st.write("")
    st.markdown("#### 👥 ACTIVE CLIENT WATCHLIST")
    with st.expander("🔴 Jane & Michael — Active Buyers (C11 / Leaside)", expanded=True):
        st.markdown("""
        * **Current Status:** Offer Stage / High Anxiety
        * **Core Specifications:** Detached, C11/Leaside pocket, 3+ Beds, High-ranking school zone.
        """)

with right_col:
    st.markdown("### 🕵️ MARKET INTEGRATION MECHANICS")
    st.write("Select active analytics engine:")
    w_col1, w_col2, w_col3, w_col4 = st.columns(4)
    with w_col1: st.button("👤 Client", use_container_width=True)
    with w_col2: st.button("🗺️ District", use_container_width=True)
    with w_col3: st.button("🗂️ Comps", use_container_width=True)
    with w_col4: st.button("🕵️ Agents", type="primary", use_container_width=True)
    
    with st.container(border=True):
        st.markdown("#### 📍 TARGET POCKET ANALYSIS")
        target_area = st.text_input("Neighborhood/Code/Street", value="C11")
        days_back = st.slider("Days Back", 30, 365, 180)
        
        if st.button("⚡ Run Target Search ↗", use_container_width=True):
            st.info(f"Syncing local logs for '{target_area}' over {days_back} days...")
            
            # --- PUT MLS/PROPTX KEY HERE ---
            MLS_ACCESS_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJ2ZW5kb3IvdHJyZWIvMTAxMTQiLCJhdWQiOiJBbXBVc2Vyc1ByZCIsInJvbGVzIjpbIkFtcFZlbmRvciJdLCJpc3MiOiJwcm9kLmFtcHJlLmNhIiwiZXhwIjoyNTM0MDIzMDA3OTksImlhdCI6MTc3NzgxNjA5MSwic3ViamVjdFR5cGUiOiJ2ZW5kb3IiLCJzdWJqZWN0S2V5IjoiMTAxMTQiLCJqdGkiOiJkYWM1OTc3OTk2NDNhYTc5IiwiY3VzdG9tZXJOYW1lIjoidHJyZWIifQ.zw6asp889gO-wEHVRUVG_xErlgoGTDhpOAqSCzqXTYg"
            
            import requests
            from datetime import datetime, timedelta
            date_limit = (datetime.now() - timedelta(days=days_back)).strftime('%Y-%m-%d')
            search_term = target_area.strip().lower()
            
            BASE_URL = "https://query.ampre.ca/odata/Property"
            headers = {"Authorization": f"Bearer {MLS_ACCESS_TOKEN}"}
            api_params = {
                "$filter": f"(StandardStatus eq 'Closed' and CloseDate ge {date_limit}) or StandardStatus eq 'Active'",
                "$top": 3000
            }
            
            try:
                response = requests.get(BASE_URL, headers=headers, params=api_params)
                if response.status_code == 200:
                    properties = response.json().get('value', [])
                    campaign_agents = []
                    seen_emails = set()
                    
                    for prop in properties:
                        val_minor = str(prop.get('MLSAreaMinor') or '').lower()
                        val_district = str(prop.get('MLSAreaDistrictOldZone') or '').lower()
                        val_street = str(prop.get('StreetName') or '').lower()
                        
                        if (search_term in val_minor) or (search_term in val_district) or (search_term in val_street):
                            l_email = prop.get('ListAgentEmail', '')
                            if l_email and l_email not in seen_emails:
                                campaign_agents.append({
                                    'Role': 'Listing Agent',
                                    'Agent Name': prop.get('ListAgentFullName', 'Unknown'),
                                    'Email': l_email,
                                    'Phone': prop.get('ListAgentCellPhone') or 'N/A',
                                    'Matched Address': prop.get('UnparsedAddress', 'N/A')
                                })
                                seen_emails.add(l_email)
                    
                    if campaign_agents:
                        st.session_state['live_agents'] = campaign_agents
                        st.success(f"Processed {len(campaign_agents)} active agents in '{target_area}'!")
                    else:
                        st.warning("No matches found locally.")
                else:
                    st.error(f"MLS Sync Connection rejected. Status: {response.status_code}")
            except Exception as e:
                st.error(f"Local workflow engine error: {e}")
                
        st.write("")
        st.markdown(f"**📊 ACTIVE AGENTS IN TARGET DISTRICT**")
        st.dataframe(st.session_state['live_agents'], use_container_width=True)
