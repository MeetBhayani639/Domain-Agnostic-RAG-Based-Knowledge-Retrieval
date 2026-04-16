from flask import Flask, render_template, request
from dotenv import load_dotenv
import os
import logging

from langchain_pinecone import PineconeVectorStore
from src.helper import download_embeddings
from retrieve_result import retrieval_result, result_after_retrieval

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
load_dotenv()

# Load environment variables
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not PINECONE_API_KEY or not GROQ_API_KEY:
    raise ValueError("Missing required API keys: PINECONE_API_KEY and GROQ_API_KEY")

# Initialize embeddings and vector store
embeddings = download_embeddings()
INDEX_NAME = "medical-vector"

try:
    docsearch = PineconeVectorStore.from_existing_index(
        index_name=INDEX_NAME,
        embedding=embeddings
    )
    logger.info(f"Connected to Pinecone index: {INDEX_NAME}")
except Exception as e:
    logger.error(f"Failed to connect to Pinecone: {e}")
    raise


@app.route("/")
def index():
    """Render the chat interface."""
    return render_template("chat.html")


@app.route("/get", methods=["POST"])
def chat():
    """Process user query and return AI-generated response."""
    try:
        user_query = request.form.get("msg", "").strip()
        
        if not user_query:
            return "Please enter a question."
        
        logger.info(f"Processing query: {user_query[:50]}...")
        
        # Retrieve relevant documents
        docs = retrieval_result(user_query, docsearch)
        
        if not docs:
            return "I couldn't find relevant information for that question. Please try another query."
        
        # Generate response using LLM
        response = result_after_retrieval(
            api_key=GROQ_API_KEY or "",
            query=user_query,
            docs=docs
        )
        
        return response
    
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        return f"An error occurred: {str(e)}"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8081, debug=True)
