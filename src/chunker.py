'''Split text into chunks on sentence boundaries.'''

from __future__ import annotations

DEFAULT_SIZE = 1200


def split_sentences(text: str) -> list[str]:
    '''Return sentences with surrounding whitespace removed.'''
    sentences: list[str] = []
    start = 0
    index = 0
    length = len(text)
    closing = chr(34) + chr(39) + ')]}'
    while index < length:
        char = text[index]
        if char in '.!?':
            end = index + 1
            while end < length and text[end] in closing:
                end += 1
            if end >= length or text[end].isspace():
                while end < length and text[end].isspace():
                    end += 1
                piece = text[start:end].strip()
                if piece:
                    sentences.append(piece)
                start = end
                index = end
                continue
        index += 1
    tail = text[start:].strip()
    if tail:
        sentences.append(tail)
    return sentences


def chunk_text(text: str, size: int = DEFAULT_SIZE) -> list[str]:
    '''Group sentences into chunks that stay near size characters.'''
    if size <= 0:
        raise ValueError('size must be greater than zero')
    sentences = split_sentences(text)
    chunks: list[str] = []
    current: list[str] = []
    current_length = 0
    for sentence in sentences:
        addition = len(sentence) + (1 if current else 0)
        if current and current_length + addition > size:
            chunks.append(' '.join(current))
            current = []
            current_length = 0
        current.append(sentence)
        current_length += len(sentence) + (1 if len(current) > 1 else 0)
    if current:
        chunks.append(' '.join(current))
    return chunks
