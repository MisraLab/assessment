import streamlit as st
import pandas as pd
import os

# --- CONFIGURATION ---
ADMIN_PASSWORD = "teach"  # Simple password for you to access the dashboard
DATA_FILE = "class_responses.csv"

# --- SETUP PAGE ---
st.set_page_config(page_title="Generative Thinking", page_icon="🧠")

# --- DATA MANAGEMENT ---
def load_data():
    if not os.path.exists(DATA_FILE):
        return pd.DataFrame()
    return pd.read_csv(DATA_FILE)

def save_response(data):
    df = load_data()
    new_row = pd.DataFrame([data])
    df = pd.concat([df, new_row], ignore_index=True)
    df.to_csv(DATA_FILE, index=False)

# --- SIDEBAR (INSTRUCTOR ONLY) ---
with st.sidebar:
    st.header("Instructor Control 🔒")
    pwd = st.text_input("Admin Password", type="password")
    
    if pwd == ADMIN_PASSWORD:
        st.success("Access Granted")
        show_results = st.toggle("Show Live Results", value=False)
        if st.button("Clear All Data"):
            if os.path.exists(DATA_FILE):
                os.remove(DATA_FILE)
            st.rerun()
    else:
        show_results = False

# --- MAIN APP LOGIC ---

# If Instructor Mode is ON and Toggle is ON, show the Dashboard
if pwd == ADMIN_PASSWORD and show_results:
    st.title("📊 Class Results")
    
    df = load_data()
    
    if not df.empty:
        # 1. Alphabet Soup Analysis
        st.subheader("🥣 Alphabet Soup (Knowledge Check)")
        acronyms = ["LLM", "RAG", "CoT", "RLHF", "GAN", "MCP", "LoRA"]
        
        # Calculate percentages for checkboxes
        stats = {}
        for acro in acronyms:
            if acro in df.columns:
                stats[acro] = df[acro].sum()
        
        chart_data = pd.DataFrame(list(stats.items()), columns=["Acronym", "Count"])
        st.bar_chart(chart_data.set_index("Acronym"))

        # 2. Vibe Check Analysis
        st.subheader("🔮 The Vibe")
        if "Vibe" in df.columns:
            vibe_counts = df["Vibe"].value_counts()
            st.bar_chart(vibe_counts)

        # 3. Experience Stats
        st.subheader("🕵️ Experience")
        cols = st.columns(3)
        if "System Prompt" in df.columns:
            cols[0].metric("Wrote System Prompt", f"{df['System Prompt'].sum()} Students")
        if "Run Local" in df.columns:
            cols[1].metric("Ran Local Model", f"{df['Run Local'].sum()} Students")
        
        st.divider()
        st.write(f"Total Responses: {len(df)}")
    else:
        st.info("No responses yet. Waiting for students...")

# Otherwise, show the Student Survey
else:
    st.title("🧠 Generative Thinking")
    st.write("Quick knowledge check to get us started. No grading, just data.")
    
    with st.form("student_form"):
        st.subheader("1. 🥣 Alphabet Soup")
        st.write("Check the box ONLY if you can explain what the acronym stands for:")
        
        # We use a dictionary to collect these
        knowledge = {}
        c1, c2 = st.columns(2)
        knowledge["LLM"] = c1.checkbox("LLM")
        knowledge["RAG"] = c1.checkbox("RAG")
        knowledge["CoT"] = c1.checkbox("CoT")
        knowledge["RLHF"] = c1.checkbox("RLHF")
        knowledge["GAN"] = c2.checkbox("GAN")
        knowledge["MCP"] = c2.checkbox("MCP")
        knowledge["LoRA"] = c2.checkbox("LoRA")

        st.subheader("2. 🕵️ Experience Check")
        exp_sys = st.checkbox("I have written a custom 'System Prompt'")
        exp_local = st.checkbox("I have run an open-source model locally")

        st.subheader("3. 🔮 The Vibe Check")
        vibe = st.radio(
            "Which statement matches your current mood?",
            [
                "The Optimist: 'AI is going to 10x my productivity.'",
                "The Skeptic: 'This is just a really advanced autocomplete.'",
                "The Panic: 'I am just here so I don't get replaced.'",
                "The Zen: 'I am just flowing with the latent space.'"
            ]
        )

        submitted = st.form_submit_button("Submit")

        if submitted:
            # Flatten data for saving
            response_data = knowledge
            response_data["System Prompt"] = exp_sys
            response_data["Run Local"] = exp_local
            response_data["Vibe"] = vibe
            
            save_response(response_data)
            st.success("Response recorded! Look at the big screen.")
