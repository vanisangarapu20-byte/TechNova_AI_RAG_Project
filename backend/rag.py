
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

from backend.config import DOCUMENTS_DIR, CHROMA_DIR


COLLECTION_NAME = "technova_knowledge"


# 1. Load embedding model
def get_embeddings():
    return HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )


# 2. Load PDFs and build vector database
def build_index():

    documents_path = Path(DOCUMENTS_DIR)
    chroma_path = Path(CHROMA_DIR)

    pdf_files = list(documents_path.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF files found in {documents_path}"
        )

    documents = []

    # Load PDF documents
    for pdf_path in pdf_files:

        loader = PyPDFLoader(str(pdf_path))
        pages = loader.load()

        for page in pages:
            page.metadata["source_file"] = pdf_path.name

        documents.extend(pages)

    if not documents:
        raise ValueError("No readable PDF pages found.")

    # Split documents into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=700,
        chunk_overlap=120
    )

    chunks = splitter.split_documents(documents)

    if not chunks:
        raise ValueError("No text chunks generated.")

    # Create directory
    chroma_path.mkdir(parents=True, exist_ok=True)

    # Rebuild collection to avoid duplicate chunks
    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=get_embeddings(),
        persist_directory=str(chroma_path)
    )

    vector_store.delete_collection()

    # Store fresh embeddings
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=get_embeddings(),
        collection_name=COLLECTION_NAME,
        persist_directory=str(chroma_path)
    )

    return {
        "pdf_files": len(pdf_files),
        "pages": len(documents),
        "chunks": len(chunks)
    }


# 3. Connect to existing vector database
def get_vector_store():

    chroma_path = Path(CHROMA_DIR)

    if not chroma_path.exists():
        raise RuntimeError(
            "ChromaDB not found. Run python -m backend.ingest first."
        )

    store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=get_embeddings(),
        persist_directory=str(chroma_path)
    )

    if store._collection.count() == 0:
        raise RuntimeError(
            "ChromaDB collection is empty. Run document ingestion first."
        )

    return store


# 4. Search relevant knowledge
def search_knowledge(question: str, k: int = 4) -> str:

    store = get_vector_store()

    results = store.similarity_search(
        question,
        k=k
    )

    if not results:
        return "No matching knowledge document was found."

    formatted_results = []

    for i, doc in enumerate(results, start=1):

        source = doc.metadata.get(
            "source_file",
            doc.metadata.get("source", "unknown")
        )

        page = doc.metadata.get("page", "unknown")

        formatted_results.append(
            f"[Source {i}: {source}, page {page}]\n"
            f"{doc.page_content}"
        )

    return "\n\n".join(formatted_results)
