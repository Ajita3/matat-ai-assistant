
from pathlib import Path


def load_documents():
    """
    Load all Markdown documents from the documents folder.
    """

    # Find the project root directory
    project_root = Path(__file__).resolve().parents[2]

    # Locate the documents folder
    documents_path = project_root / "documents"

    # Check whether the folder exists
    if not documents_path.exists():
        raise FileNotFoundError(
            f"Documents folder not found: {documents_path}"
        )

    documents = []

    # Read every Markdown file
    for file_path in sorted(documents_path.glob("*.md")):

        # Read file content using UTF-8
        content = file_path.read_text(encoding="utf-8")

        documents.append({
            "document": file_path.name,
            "content": content
        })

    if not documents:
        raise ValueError("No Markdown documents found.")

    print(f"Loaded {len(documents)} documents successfully.")

    return documents
