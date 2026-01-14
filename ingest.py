import os
import json
from langchain_core.documents import Document
from langchain_chroma import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings

def load_oas_to_vectorstore(json_path, api_key=None):
    """
    Parses an OpenAPI Spec JSON and creates a local ChromaDB vector store.
    Uses HuggingFace embeddings to remain functional without OpenAI credits.
    """
    
    # 1. Initialize Local Embeddings (Free & Offline)
    # This model converts text into 384-dimensional vectors
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    current_dir = os.path.dirname(os.path.abspath(__file__))
    persist_dir = os.path.join(current_dir, "chroma_db")
    
    # 2. Check for existing database to avoid re-indexing unnecessarily
    if os.path.exists(persist_dir):
        if not os.path.isdir(persist_dir):
            os.remove(persist_dir) 
        elif os.listdir(persist_dir):
            print("--- Loading existing ChromaDB from disk ---")
            return Chroma(persist_directory=persist_dir, embedding_function=embeddings)
    
    # 3. Load and Parse the JSON file
    if not os.path.exists(json_path):
        raise FileNotFoundError(f"Could not find the file at {json_path}")
        
    with open(json_path, 'r') as f:
        spec = json.load(f)
    
    docs = []
    # Loop through the 'paths' object in the OAS
    for path, methods in spec.get("paths", {}).items():
        for method, info in methods.items():
            summary = info.get('summary', 'No summary available')
            
            # --- Advanced Extraction Logic ---
            # This looks into the nested OpenStack JSON 'examples' to find version details
            detail_str = ""
            try:
                # Navigating the nested structure: responses -> 200 -> content -> application/json -> examples
                responses = info.get('responses', {}).get('200', {}).get('content', {}).get('application/json', {}).get('examples', {}).get('foo', {}).get('value', {})
                
                if "versions" in responses:
                    for v in responses["versions"]:
                        detail_str += f"\n• Version: {v.get('id')} | Status: {v.get('status')} | Updated: {v.get('updated')}"
                elif "version" in responses:
                    v = responses["version"]
                    detail_str += f"\n• ID: {v.get('id')} | Status: {v.get('status')} | Updated: {v.get('updated')}"
            except Exception:
                # If the JSON structure varies, we fall back to just the summary
                pass

            # Combine path, summary, and extracted details into one searchable document
            content = f"Endpoint: {path}\nSummary: {summary}{detail_str}"
            
            # Store metadata so we can display the path in the UI
            metadata = {
                "path": path, 
                "method": method.upper()
            }
            
            docs.append(Document(page_content=content, metadata=metadata))
    
    # 4. Terminal Debugging Message
    print(f"--- SUCCESS: Vectorized {len(docs)} API endpoints from {json_path} ---")
    
    # 5. Create and persist the Vector Store
    vectorstore = Chroma.from_documents(
        documents=docs, 
        embedding=embeddings,
        persist_directory=persist_dir
    )
    
    return vectorstore