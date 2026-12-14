import hashlib

from io import BytesIO

from pathlib import Path

from openai import OpenAI

from pypdf import PdfReader

from sqlalchemy import select

from database import SessionLocal

from models import KnowledgeDocument, KnowledgeChunk

from config import (
    OPENAI_API_KEY,
    EMBEDDING_MODEL,
    EMBEDDING_DIMENSION
)


# =========================================
# CREATE OPENAI CLIENT
# =========================================

client = OpenAI(
    api_key=OPENAI_API_KEY
)


# =========================================
# STEP 1: EXTRACT DOCUMENT TEXT
# =========================================

def extract_text(filename: str, content: bytes):

    extension = Path(filename).suffix.lower()

    # Extract text from PDF.

    if extension == ".pdf":

        reader = PdfReader(
            BytesIO(content)
        )

        return "\n".join(

            page.extract_text() or ""

            for page in reader.pages
        )


    # Read text and Markdown files.

    if extension in [".txt", ".md", ".csv"]:

        return content.decode("utf-8-sig")


    raise ValueError(
        "Unsupported file format"
    )


# =========================================
# STEP 2: DOCUMENT CHUNKING
# =========================================

def split_text(
    text: str,
    chunk_size: int = 800,
    overlap: int = 150
):

    chunks = []

    step = chunk_size - overlap

    for start in range(0, len(text), step):

        chunk = text[
            start:start + chunk_size
        ].strip()

        if chunk:

            chunks.append(chunk)

        if start + chunk_size >= len(text):

            break

    return chunks


# =========================================
# STEP 3: GENERATE EMBEDDINGS
# =========================================

def generate_embeddings(texts: list[str]):

    # Generate multiple embeddings
    # using one API request.

    result = client.embeddings.create(

        model=EMBEDDING_MODEL,

        input=texts,

        dimensions=EMBEDDING_DIMENSION
    )

    # Preserve original input order.

    return [

        item.embedding

        for item in sorted(
            result.data,
            key=lambda item: item.index
        )
    ]


# =========================================
# STEP 4: DOCUMENT INGESTION
# =========================================

def ingest_document(
    filename: str,
    content: bytes
):

    # Prevent duplicate document ingestion.

    document_hash = hashlib.sha256(
        content
    ).hexdigest()


    with SessionLocal() as db:

        existing = db.scalar(

            select(KnowledgeDocument).where(

                KnowledgeDocument.document_hash
                == document_hash
            )
        )

        if existing:

            return {

                "status": "ALREADY_INDEXED",

                "document_id": existing.id,

                "filename": existing.filename
            }


        # Extract text from uploaded file.

        text = extract_text(
            filename,
            content
        )

        if not text.strip():

            raise ValueError(
                "Document contains no readable text"
            )


        # Create document chunks.

        chunks = split_text(text)

        print("Total chunks:", len(chunks))


        # Generate vectors for all chunks.

        embeddings = generate_embeddings(
            chunks
        )


        # Store document metadata.

        document = KnowledgeDocument(

            filename=Path(filename).name,

            document_hash=document_hash
        )

        db.add(document)

        # Obtain generated document ID.

        db.flush()


        # Store each chunk with its embedding.

        for index, (chunk, embedding) in enumerate(

            zip(chunks, embeddings)

        ):

            knowledge_chunk = KnowledgeChunk(

                document_id=document.id,

                chunk_number=index,

                content=chunk,

                embedding=embedding
            )

            db.add(knowledge_chunk)


        document_id = document.id

        db.commit()

        print("Document indexed:", filename)

        return {

            "status": "INDEXED",

            "document_id": document_id,

            "filename": filename,

            "chunks": len(chunks)
        }


# =========================================
# STEP 5: SEMANTIC VECTOR SEARCH
# =========================================

def search_knowledge(

    question: str,

    top_k: int = 3,

    min_score: float = 0.30

):

    # Convert question into a vector.

    query_embedding = generate_embeddings(
        [question]
    )[0]


    # pgvector cosine distance operation.

    distance = (

        KnowledgeChunk.embedding.cosine_distance(

            query_embedding
        )
    )


    with SessionLocal() as db:

        # JOIN chunks with document metadata.

        statement = (

            select(

                KnowledgeChunk.content,

                KnowledgeDocument.filename,

                distance.label("distance")
            )

            .join(

                KnowledgeDocument,

                KnowledgeChunk.document_id
                == KnowledgeDocument.id
            )

            .order_by(distance)

            .limit(top_k)
        )


        rows = db.execute(statement).all()

        results = []


        for row in rows:

            # Convert cosine distance
            # into cosine similarity.

            similarity = 1 - float(row.distance)


            # Ignore low-scoring chunks.

            if similarity < min_score:

                continue


            results.append({

                "source": row.filename,

                "content": row.content,

                "score": round(similarity, 4)
            })


            print("\n--- RAG RETRIEVAL ---")

            print("Source:", row.filename)

            print("Similarity:", similarity)


        return results


# =========================================
# TEST CUSTOM RAG
# =========================================

if __name__ == "__main__":

    question = input(
        "Enter your question: "
    )

    results = search_knowledge(question)

    for item in results:

        print(item)