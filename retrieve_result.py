from groq import Groq
from langchain_pinecone import PineconeVectorStore


def retrieval_result(query: str, docsearch: PineconeVectorStore, k: int = 3):
    """Retrieve relevant documents from Pinecone using semantic search."""
    return docsearch.similarity_search(query, k=k)


def result_after_retrieval(api_key: str, query: str, docs):
    """Generate answer using Groq LLM with retrieved context."""
    if not api_key:
        raise ValueError("GROQ_API_KEY not found in environment variables.")

    context = "\n\n".join(doc.page_content for doc in docs)
    
    prompt = f"""You are a medical knowledge assistant specializing in healthcare information from the Gale Encyclopedia of Medicine.

Answer the user's question using ONLY the provided context. If sufficient information is not available, respond with: "I don't have enough information to answer that."

User Question: {query}

Context:
{context}

Provide a clear, concise answer."""

    try:
        client = Groq(api_key=api_key)
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=1024,
            top_p=0.8,
            stream=True
        )

        response_chunks = [
            chunk.choices[0].delta.content 
            for chunk in completion 
            if chunk.choices and chunk.choices[0].delta.content
        ]
        return "".join(response_chunks)
    
    except Exception as e:
        raise RuntimeError(f"Groq API call failed: {str(e)}")
