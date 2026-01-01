import streamlit as st
import pandas as pd
import os
import time

# --- CONFIGURATION ---
ADMIN_PASSWORD = "teach"  # Password to access instructor view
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
    
    # Live Counter (Always Visible)
    df = load_data()
    count = len(df) if not df.empty else 0
    st.metric("Total Responses", count)
    
    pwd = st.text_input("Admin Password", type="password")
    
    if pwd == ADMIN_PASSWORD:
        st.success("Access Granted")
        show_results = st.toggle("Show Live Results", value=False)
        
        # Auto-Refresh Toggle for "Live" feel
        auto_refresh = st.toggle("🔄 Auto-Refresh (5s)", value=False)
        
        # Download Button
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "rb") as file:
                st.download_button(
                    label="📥 Download CSV",
                    data=file,
                    file_name="student_data.csv",
                    mime="text/csv"
                )
        
        if st.button("Clear All Data"):
            if os.path.exists(DATA_FILE):
                os.remove(DATA_FILE)
            st.rerun()

        # Handle Auto-Refresh
        if auto_refresh:
            time.sleep(5)
            st.rerun()

    else:
        show_results = False

# --- MAIN APP LOGIC ---

# INSTRUCTOR VIEW
if pwd == ADMIN_PASSWORD and show_results:
    st.title("📊 Class Results")
    
    if not df.empty:
        # 1. Alphabet Soup Analysis
        st.subheader("🥣 Alphabet Soup (Knowledge Check)")
        # Added GPT to the list
        acronyms = ["GPT", "LLM", "RAG", "CoT", "RLHF", "GAN", "MCP", "LoRA"]
        
        stats = {}
        for acro in acronyms:
            if acro in df.columns:
                stats[acro] = df[acro].sum()
        
        chart_data = pd.DataFrame(list(stats.items()), columns=["Acronym", "Count"])
        st.bar_chart(chart_data.set_index("Acronym"))

        # 2. Experience Stats
        st.subheader("🕵️ Experience Level")
        
        # Metrics for the binary questions
        c1, c2, c3 = st.columns(3)
        if "Paid Sub" in df.columns:
            c1.metric("Paid Subscriber", f"{df['Paid Sub'].sum()}")
        if "API Key" in df.columns:
            c2.metric("Used API Key", f"{df['API Key'].sum()}")
        if "Run Local" in df.columns:
            c3.metric("Ran Local Model", f"{df['Run Local'].sum()}")

        # 3. Vibe Check Analysis
        st.subheader("🔮 The Vibe")
        if "Vibe" in df.columns:
            vibe_counts = df["Vibe"].value_counts()
            st.bar_chart(vibe_counts)

    else:
        st.info("No responses yet. Waiting for students...")

# STUDENT VIEW
else:
    st.title("🧠 Generative Thinking")
    st.write("Quick knowledge check. No grading, just data.")
    
    with st.form("student_form"):
        st.subheader("1. 🥣 Alphabet Soup")
        st.write("Check the box ONLY if you can explain what the acronym stands for:")
        
        knowledge = {}
        c1, c2 = st.columns(2)
        # Added GPT here
        knowledge["GPT"] = c1.checkbox("GPT")
        knowledge["LLM"] = c1.checkbox("LLM")
        knowledge["RAG"] = c1.checkbox("RAG")
        knowledge["CoT"] = c1.checkbox("CoT")
        
        knowledge["RLHF"] = c2.checkbox("RLHF")
        knowledge["GAN"] = c2.checkbox("GAN")
        knowledge["MCP"] = c2.checkbox("MCP")
        knowledge["LoRA"] = c2.checkbox("LoRA")

        st.subheader("2. 🕵️ Experience Check")
        st.write("Have you ever...")
        # Expanded questions
        exp_sub = st.checkbox("Paid for an AI tool (ChatGPT Plus, Claude Pro, etc.)")
        exp_api = st.checkbox("Used an API Key (OpenAI, Anthropic, etc.)")
        exp_sys = st.checkbox("Written a custom 'System Prompt'")
        exp_local = st.checkbox("Run an open-source model locally")
        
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
            response_data = knowledge
            response_data["Paid Sub"] = exp_sub
            response_data["API Key"] = exp_api
            response_data["System Prompt"] = exp_sys
            response_data["Run Local"] = exp_local
            response_data["Vibe"] = vibe
            
            save_response(response_data)
            st.success("Response recorded! Look at the big screen.")
