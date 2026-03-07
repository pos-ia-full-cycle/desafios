import os
from dotenv import load_dotenv

from search import search_prompt
from langchain_openai import OpenAIEmbeddings
from langchain_postgres import PGVector

load_dotenv()


def main():
    for k in ("OPENAI_API_KEY", "DATABASE_URL", "PG_VECTOR_COLLECTION_NAME"):
        if not os.getenv(k):
            raise RuntimeError(f"Environment variable {k} is not set")

    embeddings_model = os.getenv("OPENAI_EMBEDDING_MODEL")
    if not embeddings_model:
        raise RuntimeError("Environment variable OPENAI_EMBEDDING_MODEL is not set")

    embeddings = OpenAIEmbeddings(model=embeddings_model)

    store = PGVector(
        embeddings=embeddings,
        collection_name=os.getenv("PG_VECTOR_COLLECTION_NAME"),
        connection=os.getenv("DATABASE_URL"),
        use_jsonb=True,
    )

    chain = search_prompt()

    print("Faça sua pergunta (ou 'sair'):")
    while True:
        question = input("PERGUNTA: ").strip()
        if not question:
            continue
        if question.lower() in {"sair", "exit", "quit"}:
            break

        docs_with_scores = store.similarity_search_with_score(question, k=10)
        context = "\n\n---\n\n".join([doc.page_content for doc, _ in docs_with_scores])
        response = chain.invoke({"contexto": context, "pergunta": question})
        print(f"RESPOSTA: {response}")


if __name__ == "__main__":
    main()
