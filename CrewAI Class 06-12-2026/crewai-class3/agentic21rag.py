import chromadb
import hashlib

from openai import OpenAI
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


client = OpenAI()


#create vector db --> chromadb
chroma_client = chromadb.PersistentClient(
    path="./chroma_db"
)

# create colletion 
collection = chroma_client.get_or_create_collection(
    name="academy_knowledge",
    metadata={"hnsw:space": "cosine"}
)

# function to generate embedding
def generate_embedding(text: str):

    # Call OpenAI's embedding model.

    response = client.embeddings.create(

        model="text-embedding-3-small",

        input=text
    )

    # Return the numerical vector.

    return response.data[0].embedding

# chuncking

def split_document(
    text: str,
    chunk_size=300,
    overlap=50
):

    chunks = []

    step = chunk_size - overlap

    # Move through the document using
    # overlapping character-based chunks.

    for start in range(0, len(text), step):

        chunk = text[
            start:start + chunk_size
        ].strip()

        if chunk:
            chunks.append(chunk)

        # Stop after reaching the end.
        if start + chunk_size >= len(text):
            break

    return chunks

# Ingestion

def ingest_document(file_path: str):

    path = Path(file_path)

    # Read the document content.
    text = path.read_text(encoding="utf-8")

    # Generate a hash of the document content.
    # Used to identify unchanged documents.

    document_hash = hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()

    source = str(path.resolve())

    # Check whether this document is already indexed.

    existing = collection.get(
        where={"source": source},
        include=["metadatas"]
    )

    if existing["ids"] and all(
        metadata.get("document_hash") == document_hash
        for metadata in existing["metadatas"]
    ):

        print("Document already indexed:", path.name)

        return


    # Split document into smaller chunks.

    chunks = split_document(text)

    ids = []
    embeddings = []
    metadatas = []


    for index, chunk in enumerate(chunks):

        # Generate a unique ID for each chunk.

        chunk_id = hashlib.sha256(
            f"{source}:{document_hash}:{index}".encode()
        ).hexdigest()

        ids.append(chunk_id)

        # Generate the embedding for this chunk.

        embeddings.append(
            generate_embedding(chunk)
        )

        # Store useful information about the chunk.

        metadatas.append({
            "source": source,
            "document_hash": document_hash,
            "chunk_number": index
        })


    # Remove the older version of this document.

    if existing["ids"]:
        collection.delete(ids=existing["ids"])


    # Store chunks and vectors in ChromaDB.

    if chunks:

        collection.upsert(
            ids=ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadatas
        )

    print("Document indexed:", path.name)

    print("Number of chunks:", len(chunks))

#semantic search
def search_knowledge(
    question: str,
    top_k: int = 3
):

    # If the database is empty,
    # there is nothing to retrieve.

    if collection.count() == 0:
        return "Knowledge database is empty."


    # Convert the question into an embedding.

    query_embedding = generate_embedding(
        question
    )


    # Search for similar document vectors.

    results = collection.query(

        query_embeddings=[query_embedding],

        # Retrieve up to top_k chunks.
        n_results=min(
            top_k,
            collection.count()
        ),

        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )


    documents = results["documents"][0]

    metadatas = results["metadatas"][0]

    distances = results["distances"][0]


    retrieved_chunks = []


    for document, metadata, distance in zip(
        documents,
        metadatas,
        distances
    ):

        # With cosine distance:
        # similarity = 1 - cosine distance

        similarity = 1 - distance

        print("\n--- RETRIEVED CHUNK ---")

        print("Source:", metadata["source"])

        print("Similarity:", round(similarity, 4))

        print("Content:", document)


        # Prepare information for the LLM.

        retrieved_chunks.append(
            f"Source: {metadata['source']}\n"
            f"Similarity: {similarity:.4f}\n"
            f"Content: {document}"
        )


    return "\n\n".join(retrieved_chunks)
