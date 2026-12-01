from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from backend.config import DOCUMENTS_DIR, CHROMA_DIR

COLLECTION_NAME = "technova_knowledge"

def get_embeddings():
    return HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

def build_index():
    pdf_files = list(Path(DOCUMENTS_DIR).glob("*.pdf"))
    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF files found in {DOCUMENTS_DIR}. Put the runbook PDFs in data/documents/."
        )

    documents = []
    for pdf_path in pdf_files:
        loader = PyPDFLoader(str(pdf_path))
        pages = loader.load()
        for page in pages:
            page.metadata["source_file"] = pdf_path.name
        documents.extend(pages)

    splitter = RecursiveCharacterTextSplitter(chunk_size=700, chunk_overlap=120)
    chunks = splitter.split_documents(documents)

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=get_embeddings(),
        persist_directory=str(CHROMA_DIR),
        collection_name=COLLECTION_NAME,
    )
    return {"pdf_files": len(pdf_files), "pages": len(documents), "chunks": len(chunks)}

def get_vector_store():
    if not Path(CHROMA_DIR).exists():
        raise RuntimeError("Vector database not found. Run: python -m backend.ingest")
    return Chroma(
        persist_directory=str(CHROMA_DIR),
        embedding_function=get_embeddings(),
        collection_name=COLLECTION_NAME,
    )

def search_knowledge(question: str, k: int = 4) -> str:
    store = get_vector_store()
    results = store.similarity_search(question, k=k)
    if not results:
        return "No matching knowledge document was found."
    formatted = []
    for i, doc in enumerate(results, start=1):
        source = doc.metadata.get("source_file", doc.metadata.get("source", "unknown"))
        page = doc.metadata.get("page", "unknown")
        formatted.append(f"[Source {i}: {source}, page {page}]\n{doc.page_content}")
    return "\n\n".join(formatted)
