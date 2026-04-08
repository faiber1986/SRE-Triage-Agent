import os
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

# Directorio local para persistir la base de datos vectorial
CHROMA_PATH = "data/chroma_db"

# Utilizamos un modelo de embeddings ligero, local y gratuito (ideal para código y texto técnico)
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

def initialize_vector_db():
    """Carga runbooks de ejemplo y los indexa en ChromaDB si la DB no existe."""
    if os.path.exists(CHROMA_PATH):
        # Si ya existe, simplemente la cargamos de disco
        return Chroma(persist_directory=CHROMA_PATH, embedding_function=embeddings)

    print("Inicializando nueva base de datos vectorial de Runbooks...")
    
    # Creamos un archivo de runbooks simulado (Knowledge Base)
    runbooks_content = """
    # Runbook: cartservice
    Causa común de fallos: Agotamiento del pool de conexiones de Redis o timeout.
    Firma de error: RedisConnectionException, timeout, latencia alta.
    Mitigación: Escalar clúster Redis, purgar conexiones o reiniciar pods de cartservice.
    Escalación: Contactar al squad de base de datos.
    
    # Runbook: checkoutservice
    Causa común de fallos: Falla en pasarela de pago externa (Stripe/PayPal API down).
    Firma de error: PaymentGatewayTimeout, HTTP 502 Bad Gateway.
    Mitigación: Activar circuit breaker para enrutar tráfico a pasarela secundaria.
    """
    
    os.makedirs("data", exist_ok=True)
    with open("data/runbooks.txt", "w", encoding="utf-8") as f:
        f.write(runbooks_content)

    # Ingesta de datos: Carga, fragmentación (chunking) y vectorización
    loader = TextLoader("data/runbooks.txt", encoding="utf-8")
    docs = loader.load()
    
    # Partimos el texto en fragmentos para no saturar el contexto del LLM
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50)
    splits = text_splitter.split_documents(docs)

    # Creamos y persistimos la base de datos vectorial
    vectorstore = Chroma.from_documents(
        documents=splits, 
        embedding=embeddings, 
        persist_directory=CHROMA_PATH
    )
    return vectorstore

def search_runbooks(query: str) -> str:
    """Ejecuta una búsqueda de similitud en la DB vectorial."""
    vectorstore = initialize_vector_db()
    
    # Recuperamos los 2 fragmentos más relevantes
    retriever = vectorstore.as_retriever(search_kwargs={"k": 2})
    docs = retriever.invoke(query)
    
    if not docs:
        return "No se encontraron runbooks históricos relevantes para esta consulta."
    
    # Combinamos los fragmentos recuperados en un solo texto para el agente
    return "\n\n---\n\n".join([doc.page_content for doc in docs])

