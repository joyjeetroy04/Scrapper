import re
from typing import List
import tiktoken


# Choose encoding based on model
ENCODING_NAME = "cl100k_base"  # works for gpt-4o-mini, gpt-4, etc.


def clean_text(text: str) -> str:
    """
    Clean raw text by:
    - Removing extra whitespace
    - Removing weird characters
    - Normalizing spacing
    """
    if not text:
        return ""

    # Remove multiple spaces/newlines
    text = re.sub(r"\s+", " ", text)

    # Remove non-ASCII (optional, keeps it clean)
    text = text.encode("ascii", errors="ignore").decode()

    return text.strip()


def get_token_count(text: str) -> int:
    """
    Count tokens using tiktoken
    """
    encoding = tiktoken.get_encoding(ENCODING_NAME)
    tokens = encoding.encode(text)
    return len(tokens)


def chunk_text(text: str, max_tokens: int = 300) -> List[str]:
    """
    Split text into chunks that fit within token limits
    """
    encoding = tiktoken.get_encoding(ENCODING_NAME)
    tokens = encoding.encode(text)

    chunks = []

    for i in range(0, len(tokens), max_tokens):
        chunk_tokens = tokens[i:i + max_tokens]
        chunk_text = encoding.decode(chunk_tokens)
        chunks.append(chunk_text)

    return chunks


def process_review(text: str, max_tokens: int = 300) -> List[str]:
    """
    Full pipeline:
    Clean → Token check → Chunk if needed
    """
    cleaned = clean_text(text)

    token_count = get_token_count(cleaned)

    if token_count <= max_tokens:
        return [cleaned]

    return chunk_text(cleaned, max_tokens)
if __name__ == "__main__":
    sample = "This is a test review. " * 100
    chunks = process_review(sample, max_tokens=50)

    print(f"Chunks: {len(chunks)}")
    print(chunks[0])