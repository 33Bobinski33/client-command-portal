import streamlit as st
import requests
import bleach
from bleach.css_sanitizer import CSSSanitizer

css_sanitizer = CSSSanitizer()

# 1. Page Layout
st.set_page_config(page_title="Client Command Portal", layout="wide")
st.title("💼 Client Command Portal")
st.write("---")

# 2. Key Check
if "FUB_API_KEY" in st.secrets:
    FUB_API_KEY = str(st.secrets["FUB_API_KEY"]).strip()
else:
    st.error("⚠️ FUB_API_KEY is missing from your secrets.")
    st.stop()

# 3. Live Search Bar
search_query = st.text_input("🔍 Search Database by Client Name:", value="Pattie Takeuchi", placeholder="Type a real client's name...")

# 4. Data Pipeline: Fetch Client Profile
@st.cache_data(ttl=5)
def lookup_clients(query):
    url = "https://api.followupboss.com/v1/people"
    params = {"limit": 50, "sort": "updated"}
    if query:
        params["q"] = query
    try:
        response = requests.get(url, auth=(FUB_API_KEY, ''), params=params)
        if response.status_code == 200:
            return response.json().get("people", [])
        return []
    except:
        return []

# 5. Data Pipeline: Fetch Correspondence Notes
@st.cache_data(ttl=10)
def load_client_notes(person_id):
    url = "https://api.followupboss.com/v1/notes"
    params = {"personId": person_id, "limit": 30, "sort": "created DESC"}
    try:
        response = requests.get(url, auth=(FUB_API_KEY, ''), params=params)
        if response.status_code == 200:
            return response.json().get("notes", [])
        return []
    except:
        return []

client_list = lookup_clients(search_query)

if client_list:
    client_names = [f"{c.get('firstName', '')} {c.get('lastName', '')}".strip() for c in client_list]
    
    st.subheader("🎯 Selection Queue")
    selected_client_name = st.selectbox("Select Target Client File:", client_names)
    
    selected_client = next(
        c for c in client_list 
        if f"{c.get('firstName', '')} {c.get('lastName', '')}".strip() == selected_client_name
    )
    
    # Extract Client Metadata
    client_id = selected_client.get('id')
    background_info = selected_client.get('background', 'No background profile details entered yet.')
    
    st.write("---")
    st.markdown(f"## 👤 Client File: **{selected_client_name}**")
    
    # Row 1: Quick Core Stats
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Pipeline Stage", value=selected_client.get('stage', 'N/A').title())
    with col2:
        email_val = selected_client.get('emails', [{}])[0].get('value', 'No Email') if selected_client.get('emails') else 'No Email'
        st.write(f"📧 **Primary Email:** {email_val}")
    with col3:
        phone_val = selected_client.get('phones', [{}])[0].get('value', 'No Phone') if selected_client.get('phones') else 'No Phone'
        st.write(f"📱 **Primary Phone:** {phone_val}")
    
    # Row 2: Relationship / Background Profiles
    st.write("### 📂 Profile Notes & Relationships (Spouse/Partner)")
    st.info(background_info)
    
    # Row 3: Pulling the Deep Data (Correspondence & Timeline Notes)
    st.write("### 💬 Live Correspondence & Interaction Timeline")
    
    with st.spinner("Analyzing communication trails..."):
        notes = load_client_notes(client_id)
        
    if notes:
        for note in notes:
            # Build a clean visual block for every text, call log, or note found
            note_date = note.get('created', '')[:10]  # Just grab the YYYY-MM-DD
            created_by = note.get('createdByName', 'System')
            note_body = note.get('body', '')
            
            # Sanitize the HTML before rendering it
            allowed_tags = bleach.sanitizer.ALLOWED_TAGS | {'p', 'br', 'strong', 'em', 'u', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'ul', 'ol', 'li', 'a', 'span'}
            allowed_attributes = {'a': ['href', 'title'], 'span': ['style']}
            safe_note_body = bleach.clean(note_body, tags=allowed_tags, attributes=allowed_attributes, strip=True, css_sanitizer=css_sanitizer)

            with st.expander(f"📆 {note_date} | Logged by: {created_by}"):
                # Render the note content cleanly (handles HTML formatting automatically)
                st.markdown(safe_note_body, unsafe_allow_html=True)
    else:
        st.warning("No recent call logs, correspondence, or notes found inside this client's CRM history.")
        
else:
    st.warning("No clients found matching that query.")
