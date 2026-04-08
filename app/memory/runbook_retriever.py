import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

# Local directory to persist the vector database
CHROMA_PATH = "data/chroma_db"

# Utilize a lightweight, local, and free embedding model (ideal for code and technical text)
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

def initialize_vector_db():
    """Loads example runbooks and indexes them into ChromaDB if the DB does not exist."""
    if os.path.exists(CHROMA_PATH):
        # If it already exists, simply load it from disk
        return Chroma(persist_directory=CHROMA_PATH, embedding_function=embeddings)

    print("Initializing new Runbooks vector database...")
    
    # Create a simulated runbooks file (Knowledge Base)
    runbooks_content = """
    # Runbook: cartservice
    Common Root Cause: Redis connection pool exhaustion or timeout.
    Error Signature: RedisConnectionException, timeout, high latency.
    Mitigation: Scale Redis cluster, purge connections, or restart cartservice pods.
    Escalation: Contact the database squad.
    
    # Runbook: checkoutservice
    Common Root Cause: External payment gateway failure (Stripe/PayPal API down).
    Error Signature: PaymentGatewayTimeout, HTTP 502 Bad Gateway.
    Mitigation: Activate circuit breaker to route traffic to secondary gateway.
    """
    
    os.makedirs("data", exist_ok=True)
    with open("data/runbooks.txt", "w", encoding="utf-8") as f:
        f.write(runbooks_content)

    # Data ingestion: Load, fragment (chunk), and vectorize
    loader = TextLoader("data/runbooks.txt", encoding="utf-8")
    docs = loader.load()
    
    # Split text into fragments to avoid saturating the LLM context
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50)
    splits = text_splitter.split_documents(docs)

    # Create and persist the vector database
    vectorstore = Chroma.from_documents(
        documents=splits, 
        embedding=embeddings, 
        persist_directory=CHROMA_PATH
    )
    return vectorstore

def search_runbooks(query: str) -> str:
    """Executes a similarity search in the vector DB."""
    vectorstore = initialize_vector_db()
    
    # Retrieve the top 2 most relevant fragments
    retriever = vectorstore.as_retriever(search_kwargs={"k": 2})
    docs = retriever.invoke(query)
    
    if not docs:
        return "No relevant historical runbooks found for this query."
    
    # Combine retrieved fragments into a single text for the agent
    return "\n\n---\n\n".join([doc.page_content for doc in docs])
