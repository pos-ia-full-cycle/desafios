import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from langchain_community.embeddings import OpenAIEmbeddings
from langchain_community.vectorstores.pgvector import PGVector

load_dotenv()

current_dir = Path(__file__).resolve().parent.parent
PDF_PATH = current_dir / os.getenv("PDF_PATH")


def ingest_pdf():
    if not PDF_PATH:
        raise SystemExit("PDF_PATH não definido")

    if not PDF_PATH.is_file():
        raise SystemExit(f"Arquivo PDF não encontrado: {PDF_PATH}")

    docs = PyPDFLoader(PDF_PATH).load()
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

    embeddings = OpenAIEmbeddings(model=os.getenv("OPENAI_EMBEDDINGS_MODEL"))

    store = PGVector(
        embeddings=embeddings,
        collection_name=os.getenv("PG_COLLECTION_NAME"),
        connection_string=os.getenv("DATABASE_URL"),
        use_jsonb=True,
    )
    store.add_documents(documents=enriched, ids=ids)


if __name__ == "__main__":
    ingest_pdf()
