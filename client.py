import chromadb
client = chromadb.PersistentClient(
    path="./data/rag_data",
)