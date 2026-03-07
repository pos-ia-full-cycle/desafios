import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_postgres import PGVector

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PDF_PATH = os.getenv("PDF_PATH")


def ingest_pdf():
    if not PDF_PATH:
        raise SystemExit("PDF_PATH não definido")

    pdf_path = Path(PDF_PATH)
    if not pdf_path.is_absolute():
        pdf_path = PROJECT_ROOT / pdf_path
    if not pdf_path.is_file():
        raise SystemExit(f"Arquivo PDF não encontrado: {pdf_path}")

    docs = PyPDFLoader(str(pdf_path)).load()
    splits = RecursiveCharacterTextSplitter(
        chunk_size=1000, chunk_overlap=150, add_start_index=False
    ).split_documents(docs)
    if not splits:
        raise SystemExit(0)

    enriched = [
        Document(
            page_content=d.page_content,
            metadata={k: v for k, v in d.metadata.items() if v not in [None, ""]},
        )
        for d in splits
    ]

    ids = [f"doc-{i}" for i in range(len(enriched))]

    embeddings_model = os.getenv("OPENAI_EMBEDDING_MODEL") or os.getenv("OPENAI_EMBEDDINGS_MODEL")
    if not embeddings_model:
        raise SystemExit("OPENAI_EMBEDDING_MODEL não definido")
    collection_name = os.getenv("PG_VECTOR_COLLECTION_NAME")
    if not collection_name:
        raise SystemExit("PG_VECTOR_COLLECTION_NAME não definido")
    connection = os.getenv("DATABASE_URL")
    if not connection:
        raise SystemExit("DATABASE_URL não definido")

    embeddings = OpenAIEmbeddings(model=embeddings_model)

    store = PGVector(
        embeddings=embeddings,
        collection_name=collection_name,
        connection=connection,
        use_jsonb=True,
    )
    store.add_documents(documents=enriched, ids=ids)


if __name__ == "__main__":
    ingest_pdf()
