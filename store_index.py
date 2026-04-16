import os
import time
import logging
from pinecone import Pinecone, ServerlessSpec
from langchain_pinecone import PineconeVectorStore
from dotenv import load_dotenv
from src.helper import load_pdf_file, text_split, download_embeddings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
INDEX_NAME = "medical-vector"
DIMENSION = 384
METRIC = "cosine"
DATA_PATH = "Data/"


def main():
    """Main function to load documents and build vector index."""
    
    # Load environment variables
    load_dotenv()
    pinecone_api_key = os.getenv("PINECONE_API_KEY")
    
    if not pinecone_api_key:
        logger.error("PINECONE_API_KEY not found in environment variables")
        raise ValueError("Missing PINECONE_API_KEY")
    
    try:
        # Step 1: Load documents
        logger.info("Loading PDF documents from %s", DATA_PATH)
        documents = load_pdf_file(DATA_PATH)
        logger.info(f"Loaded {len(documents)} pages")
        
        # Step 2: Split documents into chunks
        logger.info("Splitting documents into chunks...")
        text_chunks = text_split(documents)
        logger.info(f"Created {len(text_chunks)} text chunks")
        
        # Step 3: Generate embeddings
        logger.info("Loading HuggingFace embeddings model...")
        embeddings = download_embeddings()
        
        # Step 4: Initialize Pinecone
        logger.info("Initializing Pinecone client...")
        pc = Pinecone(api_key=pinecone_api_key)
        time.sleep(1)
        
        # Step 5: Check or create index
        existing_indexes = pc.list_indexes().names()
        
        if INDEX_NAME not in existing_indexes:
            logger.info(f"Creating new index: {INDEX_NAME}")
            pc.create_index(
                name=INDEX_NAME,
                dimension=DIMENSION,
                metric=METRIC,
                spec=ServerlessSpec(
                    cloud="aws",
                    region="us-east-1"
                )
            )
            logger.info("Waiting for index initialization...")
            time.sleep(10)
        else:
            logger.info(f"Index {INDEX_NAME} already exists")
        
        # Step 6: Upload embeddings
        logger.info("Uploading document embeddings to Pinecone...")
        PineconeVectorStore.from_documents(
            documents=text_chunks,
            embedding=embeddings,
            index_name=INDEX_NAME
        )
        
        logger.info("Document ingestion completed successfully!")
    
    except Exception as e:
        logger.error(f"Error during document ingestion: {e}")
        raise


if __name__ == "__main__":
    main()
