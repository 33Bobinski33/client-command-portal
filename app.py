import streamlit as st
import requests

# 1. Page Layout
st.set_page_config(page_title="Client Command Portal", layout="wide")

# 2. Key Check
if "FUB_API_KEY" in st.secrets:
    FUB_API_KEY = str(st.secrets["FUB_API_KEY"]).strip()
else:
    st.error("⚠️ FUB_API_KEY is missing from your secrets.")
    st.stop()

# 3. Data Pipeline: Fetch Client Profile
@st.cache_data(ttl=5)
def lookup_clients(query=None):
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

# 4. Data Pipeline: Fetch Correspondence Notes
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

# 5. Sidebar for Client Lookup and Selection
st.sidebar.header("🔍 Client Lookup")
search_query = st.sidebar.text_input("Search Database by Client Name:", value="Pattie Takeuchi", placeholder="Type a real client's name...")

recent_clients = lookup_clients()

client_list = []
warning_message = None

if search_query:
    local_matches = [
        c for c in recent_clients
        if search_query.lower() in f"{c.get('firstName', '')} {c.get('lastName', '')}".lower()
    ]

    if local_matches:
        client_list = local_matches
    else:
        api_matches = lookup_clients(search_query)
        if api_matches:
            client_list = api_matches
        else:
            client_list = recent_clients
            warning_message = "No clients found matching that query. Showing recent clients instead."
else:
    client_list = recent_clients

if warning_message:
    st.sidebar.warning(warning_message)

selected_client = None
if client_list:
    client_names = [f"{c.get('firstName', '')} {c.get('lastName', '')}".strip() for c in client_list]
    
    st.sidebar.subheader("🎯 Selection Queue")
    selected_client_name = st.sidebar.selectbox("Select Target Client File:", client_names)
    
    selected_client = next(
        (c for c in client_list if f"{c.get('firstName', '')} {c.get('lastName', '')}".strip() == selected_client_name),
        None
    )
else:
    st.sidebar.warning("No clients available.")

# 6. Main Dashboard Layout
st.title("💼 Client Command Portal")
st.write("---")

col1, col2, col3 = st.columns(3)

with col1:
    st.subheader("👤 Client Insights")
    if selected_client:
        st.write(f"**Name:** {selected_client_name}")
        st.write(f"**Pipeline Stage:** {selected_client.get('stage', 'N/A').title()}")
        email_val = selected_client.get('emails', [{}])[0].get('value', 'No Email') if selected_client.get('emails') else 'No Email'
        st.write(f"📧 **Primary Email:** {email_val}")
        phone_val = selected_client.get('phones', [{}])[0].get('value', 'No Phone') if selected_client.get('phones') else 'No Phone'
        st.write(f"📱 **Primary Phone:** {phone_val}")

        background_info = selected_client.get('background')
        if not background_info:
            background_info = 'No background profile details entered yet.'
        st.write("**📂 Profile Notes & Relationships**")
        st.info(background_info)
    else:
        st.info("Select a client to view their insights and profile.")

with col2:
    st.subheader("🏠 PropTx Market Matches")
    if selected_client:
        st.info("No active property matches currently mapped for this client.")
    else:
        st.info("Select a client to view their property matches.")

with col3:
    st.subheader("✅ Next Action Steps")
    if selected_client:
        st.info("No automated next steps generated for this client.")
    else:
        st.info("Select a client to view suggested action steps.")

# 7. Timeline
if selected_client:
    st.write("---")
    st.write("### 💬 Live Correspondence & Interaction Timeline")
    
    with st.spinner("Analyzing communication trails..."):
        notes = load_client_notes(selected_client.get('id'))
        
    if notes:
        for note in notes:
            note_date = note.get('created', '')[:10]
            created_by = note.get('createdByName', 'System')
            note_body = note.get('body', '')
            with st.expander(f"📆 {note_date} | Logged by: {created_by}"):
                st.markdown(note_body, unsafe_allow_html=True)
    else:
        st.warning("No recent call logs, correspondence, or notes found inside this client's CRM history.")
