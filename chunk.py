import os

def get_token_limit(env_path=".env"):
    with open(env_path, "r") as f:
        for line in f:
            if line.startswith("TOKEN_LIMIT="):
                return int(line.split("=", 1)[1])
    raise ValueError("TOKEN_LIMIT not found in .env")


def chunk_text(text, token_limit, overlap_ratio=0.1):
    approx_chars_per_token = 4
    max_chars = token_limit * approx_chars_per_token
    overlap_chars = int(max_chars * overlap_ratio)
    chunks = []
    start = 0
    length = len(text)

    while start < length:
        end = start + max_chars
        chunk = text[start:end]
        chunks.append(chunk)
        start = end - overlap_chars
    return chunks

def process_text(text, env_path=".env", overlap_ratio=0.1):
    token_limit = get_token_limit(env_path)
    return chunk_text(text, token_limit, overlap_ratio)




