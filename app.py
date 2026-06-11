import streamlit as st
import requests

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

if "ASANA_API_KEY" in st.secrets:
    ASANA_API_KEY = str(st.secrets["ASANA_API_KEY"]).strip()
else:
    st.error("⚠️ ASANA_API_KEY is missing from your secrets.")
    st.stop()

# 3. Sidebar: Live Search Bar & Client Selection
st.sidebar.header("Navigation & Search")
search_query = st.sidebar.text_input("🔍 Search Database by Client Name:", value="Pattie Takeuchi", placeholder="Type a real client's name...")

# 4. Data Pipeline: Fetch Client Profile
@st.cache_data(ttl=5)
def lookup_clients(query):
    url = "https://api.followupboss.com/v1/people"
    params = {"limit": 50, "sort": "updated"}

    if query:
        query_stripped = query.strip()
        if " " in query_stripped:
            parts = query_stripped.split(maxsplit=1)
            params["firstName"] = parts[0]
            params["lastName"] = parts[1]
        else:
            params["name"] = query_stripped

    try:
        response = requests.get(url, auth=(FUB_API_KEY, ''), params=params)
        if response.status_code == 200:
            people = response.json().get("people", [])
            if people:
                return people
            elif query:
                # Fallback to top 50 most recently updated clients
                fallback_params = {"limit": 50, "sort": "updated"}
                fallback_response = requests.get(url, auth=(FUB_API_KEY, ''), params=fallback_params)
                if fallback_response.status_code == 200:
                    return fallback_response.json().get("people", [])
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

# 6. Data Pipeline: Fetch Asana Tasks
@st.cache_data(ttl=10)
def load_asana_tasks(client_name):
    headers = {"Authorization": f"Bearer {ASANA_API_KEY}"}
    try:
        # 1. Get Workspace
        ws_res = requests.get("https://app.asana.com/api/1.0/workspaces", headers=headers)
        if ws_res.status_code != 200:
            return []
        workspaces = ws_res.json().get("data", [])
        if not workspaces:
            return []
        workspace_gid = workspaces[0]["gid"]

        # 2. Search for tasks related to the client
        search_url = f"https://app.asana.com/api/1.0/workspaces/{workspace_gid}/tasks/search"
        params = {
            "text": client_name,
            "opt_fields": "name,completed,memberships.section.name"
        }
        search_res = requests.get(search_url, headers=headers, params=params)

        if search_res.status_code == 200:
            return search_res.json().get("data", [])

        # Fallback if search endpoint fails (e.g., non-premium workspace)
        # Try finding a project named after the client
        proj_res = requests.get(f"https://app.asana.com/api/1.0/workspaces/{workspace_gid}/projects", headers=headers)
        if proj_res.status_code == 200:
            projects = proj_res.json().get("data", [])
            for p in projects:
                if client_name.lower() in p.get("name", "").lower():
                    tasks_res = requests.get(f"https://app.asana.com/api/1.0/projects/{p['gid']}/tasks", headers=headers, params={"opt_fields": "name,completed,memberships.section.name"})
                    if tasks_res.status_code == 200:
                        return tasks_res.json().get("data", [])
        return []
    except Exception as e:
        return []

client_list = lookup_clients(search_query)

if client_list:
    client_names = [f"{c.get('firstName', '')} {c.get('lastName', '')}".strip() for c in client_list]
    
    st.sidebar.subheader("🎯 Selection Queue")
    selected_client_name = st.sidebar.selectbox("Select Target Client File:", client_names)
    
    selected_client = next(
        c for c in client_list 
        if f"{c.get('firstName', '')} {c.get('lastName', '')}".strip() == selected_client_name
    )
    
    # Extract Client Metadata
    client_id = selected_client.get('id')
    background_info = selected_client.get('background', 'No background profile details entered yet.')
    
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
    
    # Row 2: Pulling the Deep Data (Correspondence & Timeline Notes)
    st.write("### 💬 Live Correspondence & Interaction Timeline")
    
    with st.spinner("Analyzing communication trails..."):
        notes = load_client_notes(client_id)
        
    if notes:
        for note in notes:
            # Build a clean visual block for every text, call log, or note found
            note_date = note.get('created', '')[:10]  # Just grab the YYYY-MM-DD
            created_by = note.get('createdByName', 'System')
            note_body = note.get('body', '')
            
            with st.expander(f"📆 {note_date} | Logged by: {created_by}"):
                # Render the note content cleanly (handles HTML formatting automatically)
                st.markdown(note_body, unsafe_allow_html=True)
    else:
        st.warning("No recent call logs, correspondence, or notes found inside this client's CRM history.")

    st.write("---")

    # ASANA OPERATIONS HUB
    st.markdown("## 🚀 Alex's Operations Hub (Asana Blueprint)")

    # KANBAN BOARD LAYOUT
    kanban_col1, kanban_col2, kanban_col3 = st.columns(3)

    with kanban_col1:
        st.subheader("📋 To-Do / Intake")

    with kanban_col2:
        st.subheader("⏳ Processing / Conditional")

    with kanban_col3:
        st.subheader("✅ Firm / Completed Tasks")

    with st.spinner("Syncing with Asana..."):
        asana_tasks = load_asana_tasks(selected_client_name)

    if asana_tasks:
        for task in asana_tasks:
            task_name = task.get("name", "Untitled Task")
            completed = task.get("completed", False)

            if completed:
                with kanban_col3:
                    st.success(task_name)
            else:
                section_names = [m.get("section", {}).get("name", "").lower() for m in task.get("memberships", []) if m.get("section")]
                if any("processing" in name or "conditional" in name or "progress" in name for name in section_names):
                    with kanban_col2:
                        st.warning(task_name)
                else:
                    with kanban_col1:
                        st.info(task_name)
    else:
        st.write("No Asana tasks found mapped to this client file.")
        
else:
    st.sidebar.warning("No clients found matching that query.")
    st.warning("No clients found matching that query. Please use the sidebar to search.")
