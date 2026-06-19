import streamlit as st
import requests
import bleach
from bleach.css_sanitizer import CSSSanitizer

# 1. Page Configuration
st.set_page_config(page_title="Client Command Portal", layout="wide")
st.title("💼 Client Command Portal")
st.write("---")

# 2. Key Verification
if "FUB_API_KEY" in st.secrets:
    FUB_API_KEY = str(st.secrets["FUB_API_KEY"]).strip()
else:
    st.error("⚠️ FUB_API_KEY is missing completely from Streamlit Secrets.")
    st.stop()

if "ASANA_API_KEY" in st.secrets:
    ASANA_API_KEY = str(st.secrets["ASANA_API_KEY"]).strip()
else:
    st.warning("⚠️ ASANA_API_KEY is missing from secrets. Running in sandbox mode.")
    ASANA_API_KEY = None

# 3. Pull Recent Active Database Batch with Diagnostics
@st.cache_data(ttl=5)
def load_recent_clients():
    url = "https://api.followupboss.com/v1/people"
    params = {"limit": 100, "sort": "updated"}
    try:
        response = requests.get(url, auth=(FUB_API_KEY, ''), params=params)
        if response.status_code == 200:
            return response.json().get("people", []), None
        else:
            return [], f"API Rejected Key (Status Code: {response.status_code}) - {response.text}"
    except Exception as e:
        return [], f"Network Connection Connection Failed: {str(e)}"

client_list, error_msg = load_recent_clients()

if error_msg:
    st.error(f"🔍 Diagnostic Error Information:\n\n{error_msg}")
    st.stop()

if client_list:
    client_names = [f"{c.get('firstName', '')} {c.get('lastName', '')}".strip() for c in client_list]
    
    # Sidebar Native Search Dropdown
    st.sidebar.header("Navigation & Search")
    selected_client_name = st.sidebar.selectbox("🔍 Search & Select Client:", client_names)
    
    selected_client = next(
        c for c in client_list 
        if f"{c.get('firstName', '')} {c.get('lastName', '')}".strip() == selected_client_name
    )
    
    client_id = selected_client.get('id')
    background_info = selected_client.get('background', 'No background profile details entered yet.')
    
    # Main Dashboard View
    st.markdown(f"## 👤 Client File: **{selected_client_name}**")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Pipeline Stage", value=selected_client.get('stage', 'N/A').title())
    with col2:
        email_val = selected_client.get('emails', [{}])[0].get('value', 'No Email') if selected_client.get('emails') else 'No Email'
        st.write(f"📧 **Primary Email:** {email_val}")
    with col3:
        phone_val = selected_client.get('phones', [{}])[0].get('value', 'No Phone') if selected_client.get('phones') else 'No Phone'
        st.write(f"📱 **Primary Phone:** {phone_val}")
    
    st.write("---")
    st.write("### 📂 Profile Notes & Relationships")
    st.info(background_info)
    
    # Correspondence Timeline
    st.write("### 💬 Live Correspondence Timeline")
    url_notes = "https://api.followupboss.com/v1/notes"
    notes_params = {"personId": client_id, "limit": 15, "sort": "created DESC"}
    try:
        notes_resp = requests.get(url_notes, auth=(FUB_API_KEY, ''), params=notes_params)
        notes = notes_resp.json().get("notes", []) if notes_resp.status_code == 200 else []
        if notes:
            # Prepare bleach sanitizer once
            css_sanitizer = CSSSanitizer()
            allowed_tags = list(bleach.sanitizer.ALLOWED_TAGS) + [
                'p', 'div', 'span', 'strong', 'em', 'br', 'ul', 'ol', 'li',
                'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'blockquote', 'hr', 'a', 'img'
            ]
            allowed_attributes = {
                '*': ['style', 'class'],
                'a': ['href', 'title', 'target'],
                'img': ['src', 'alt', 'width', 'height']
            }
            for note in notes:
                note_date = note.get('created', '')[:10]
                with st.expander(f"📆 {note_date} | Logged by: {note.get('createdByName', 'System')}"):
                    raw_body = note.get('body', '')
                    safe_body = bleach.clean(
                        raw_body,
                        tags=allowed_tags,
                        attributes=allowed_attributes,
                        css_sanitizer=css_sanitizer
                    )
                    st.markdown(safe_body, unsafe_allow_html=True)
        else:
            st.warning("No recent history logged for this client profile.")
    except:
        st.error("Unable to load live interaction timeline.")
        
    # Alex's Asana Operational Board Layout
    st.write("---")
    st.write("### 🚀 Alex's Operations Hub (Asana Blueprint)")
    
    as_col1, as_col2, as_col3 = st.columns(3)
    with as_col1:
        st.markdown("#### 📋 To-Do / Intake")
        st.info("🔹 **Review closing checklist**\n\nAllocated to: Alex")
        st.info("🔹 **Verify broker file documentation**\n\nAllocated to: Alex")
    with as_col2:
        st.markdown("#### ⏳ Processing / Conditional")
        st.warning("🔸 **Await status on home inspection**\n\nDue date tracking active")
    with as_col3:
        st.markdown("#### ✅ Firm / Completed Tasks")
        st.success("🎉 **Initial CRM onboarding complete**")
else:
    st.error("No data returned from CRM.")
