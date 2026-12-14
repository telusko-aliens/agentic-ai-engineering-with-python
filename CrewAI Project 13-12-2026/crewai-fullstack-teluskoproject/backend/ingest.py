from pathlib import Path

from rag_service import ingest_document


# Locate knowledge folder.

knowledge_directory = Path(
    __file__
).parent / "knowledge"


# Process all sample text files.

for file_path in knowledge_directory.glob("*.txt"):

    print("\nProcessing:", file_path.name)


    result = ingest_document(

        filename=file_path.name,

        content=file_path.read_bytes()
    )


    print(result)


print("\nKnowledge ingestion completed")