
import re


def split_large_block(text, max_chars=900, overlap=120):
    """
    Split an unusually large text block into smaller pieces.
    Preserve a small overlap between consecutive pieces.
    """

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + max_chars, len(text))

        # Try to split at a natural word boundary
        if end < len(text):
            split_point = text.rfind(" ", start, end)

            if split_point > start:
                end = split_point

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = max(start + 1, end - overlap)

    return chunks


def chunk_document(document, max_chars=900, overlap=120):
    """
    Split one document into heading-aware chunks.
    """

    content = document["content"]
    filename = document["document"]

    # Separate the document into sections using Markdown headings
    lines = content.splitlines()

    sections = []
    current_heading = "Introduction"
    current_lines = []

    for line in lines:

        if re.match(r"^#{1,6}\s+", line):

            if current_lines:
                sections.append((current_heading, "\n".join(current_lines)))

            current_heading = line.strip("# ").strip()
            current_lines = []

        else:
            current_lines.append(line)

    if current_lines:
        sections.append((current_heading, "\n".join(current_lines)))

    document_chunks = []

    for heading, section_content in sections:

        # Split section into paragraphs or Markdown blocks
        blocks = [
            block.strip()
            for block in re.split(r"\n\s*\n", section_content)
            if block.strip()
        ]

        current_chunk = ""

        for block in blocks:

            heading_prefix = f"Section: {heading}\n"

            # Handle blocks larger than our chunk limit
            available_chars = max_chars - len(heading_prefix)

            if len(block) > available_chars:

                if current_chunk:
                    document_chunks.append(current_chunk.strip())
                    current_chunk = ""

                large_parts = split_large_block(
                    block,
                    max_chars=available_chars,
                    overlap=overlap
                )

                for part in large_parts:
                    document_chunks.append(
                        heading_prefix + part
                    )

                continue

            # Add the block to the current chunk
            if not current_chunk:
                current_chunk = heading_prefix + block

            elif len(current_chunk) + len(block) + 2 <= max_chars:
                current_chunk += "\n\n" + block

            else:
                document_chunks.append(current_chunk.strip())
                current_chunk = heading_prefix + block

        if current_chunk:
            document_chunks.append(current_chunk.strip())

    # Attach source metadata to every chunk
    results = []

    for index, chunk in enumerate(document_chunks):

        results.append({
            "document": filename,
            "chunk_index": index,
            "text": chunk
        })

    return results


def chunk_documents(documents, max_chars=900, overlap=120):
    """
    Chunk all loaded documents.
    """

    all_chunks = []

    for document in documents:

        chunks = chunk_document(
            document,
            max_chars=max_chars,
            overlap=overlap
        )

        all_chunks.extend(chunks)

    return all_chunks
