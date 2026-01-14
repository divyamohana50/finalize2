import streamlit as st
import os
from ingest import load_oas_to_vectorstore
from evaluator import GOLDEN_SET, check_accuracy

# 1. Page Configuration
st.set_page_config(page_title="API Enquiry Bot", page_icon="🤖", layout="wide")

# 2. Sidebar for Configuration
with st.sidebar:
    st.header("1. Configuration")
    st.markdown("Enter your settings below to initialize the Knowledge Base.")
    
    # Store API Key (Used for LLM Chat, though Retrieval is local/free)
    api_key = st.text_input("Enter OpenAI API Key", type="password", help="Needed for the 'Chat' response logic.")
    
    # Ingestion Button
    if st.button("Index API Data"):
        if not os.path.exists("data/sample_oas.json"):
            st.error("Missing file: 'data/sample_oas.json'. Please create it first.")
        else:
            with st.spinner("Indexing API Specification locally..."):
                try:
                    # This calls your ingest.py logic
                    st.session_state.vs = load_oas_to_vectorstore("data/sample_oas.json")
                    st.success("✅ Knowledge Base Indexed!")
                except Exception as e:
                    st.error(f"Error during indexing: {e}")

# 3. Main UI Logic
st.title("🤖 API Enquiry Bot")

# Only show the interface if the Vector Store (vs) has been initialized
if "vs" in st.session_state:
    tab1, tab2 = st.tabs(["💬 Chat Enquiry", "📊 Accuracy Metrics"])

    with tab1:
        st.subheader("Query the API Documentation")
        
        # Define user_query within the correct scope
        user_query = st.chat_input("e.g., 'What are the details for version 2?'")
        
        if user_query:
            # Step A: Local Semantic Retrieval (No cost)
            results = st.session_state.vs.similarity_search(user_query, k=1)
            
            if len(results) > 0:
                path_found = results[0].metadata.get('path', 'Unknown Path')
                doc_content = results[0].page_content
                
                with st.chat_message("user"):
                    st.write(user_query)
                
                with st.chat_message("assistant"):
                    st.success(f"**Identified Endpoint:** `{path_found}`")
                    st.markdown(f"**Documentation Extract:**\n{doc_content}")
                    
                    # Optional: Warning about the Chat Quota
                    st.warning("Note: Showing retrieved documentation only. OpenAI chat response is currently limited by quota.")
            else:
                st.warning("No matching API endpoint found in the documentation.")

    with tab2:
        st.subheader("System Performance")
        if st.button("Run Accuracy Evaluation"):
            with st.spinner("Comparing retrieval results against Golden Set..."):
                actual_paths = []
                for entry in GOLDEN_SET:
                    res = st.session_state.vs.similarity_search(entry['query'], k=1)
                    actual_paths.append(res[0].metadata['path'] if res else "None")
                
                accuracy_score = check_accuracy(actual_paths, GOLDEN_SET)
                
                # Visual Metrics
                col1, col2 = st.columns(2)
                col1.metric("Retrieval Accuracy", f"{accuracy_score}%")
                
                # Comparison Table
                comparison_data = []
                for i, entry in enumerate(GOLDEN_SET):
                    comparison_data.append({
                        "Query": entry['query'],
                        "Expected": entry['expected_path'],
                        "Actual": actual_paths[i],
                        "Status": "✅" if actual_paths[i] == entry['expected_path'] else "❌"
                    })
                st.table(comparison_data)

else:
    # Initial state message
    st.info("👈 Please enter your API Key (if available) and click **'Index API Data'** in the sidebar to start.")
    
    # Display a diagram of how the system works while waiting
    st.markdown("---")
    st.markdown("### How it works")
    st.write("This bot uses **Retrieval-Augmented Generation (RAG)** to answer questions about your API.")