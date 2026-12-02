from io import BytesIO

from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter


def create_note_search(pdf_bytes: bytes):
    """Create a retriever for the uploaded PDF, reading directly from memory."""
    if not pdf_bytes:
        raise ValueError("The uploaded PDF is empty.")

    reader = PdfReader(BytesIO(pdf_bytes))
    pages = [
        Document(
            page_content=page.extract_text() or "",
            metadata={"page": page_num},
        )
        for page_num, page in enumerate(reader.pages)
    ]

    if not pages or not any(page.page_content.strip() for page in pages):
        raise ValueError("No readable text was found. Scanned PDFs need OCR first.")

    chunks = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100,
    ).split_documents(pages)

    embeddings = OllamaEmbeddings(model="nomic-embed-text")
    store = FAISS.from_documents(chunks, embeddings)
    return store.as_retriever(search_kwargs={"k": 3})
