'''Split long text into overlapping chunks on sentence boundaries.'''

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

DEFAULT_SIZE = 1200
DEFAULT_OVERLAP = 150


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


def chunk_text(text: str, size: int = DEFAULT_SIZE, overlap: int = DEFAULT_OVERLAP) -> list[str]:
    '''Split text into chunks no larger than size when sentences allow it.'''
    if size <= 0:
        raise ValueError('size must be greater than zero')
    if overlap < 0:
        raise ValueError('overlap must be zero or greater')
    if overlap >= size:
        raise ValueError('overlap must be smaller than size')
    sentences = split_sentences(text)
    if not sentences:
        return []
    chunks: list[str] = []
    start = 0
    total = len(sentences)
    while start < total:
        end = start
        current_length = 0
        while end < total:
            addition = len(sentences[end])
            if current_length:
                addition += 1
            if current_length and current_length + addition > size:
                break
            current_length += addition
            end += 1
        if end == start:
            end = start + 1
        chunks.append(' '.join(sentences[start:end]))
        if end >= total:
            break
        next_start = end
        overlap_length = 0
        cursor = end - 1
        while cursor > start:
            addition = len(sentences[cursor])
            if overlap_length:
                addition += 1
            if overlap_length + addition > overlap:
                break
            overlap_length += addition
            next_start = cursor
            cursor -= 1
        if next_start <= start:
            next_start = end
        start = next_start
    return chunks


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog='chunker', description='Split text into overlapping sentence chunks.')
    parser.add_argument('path', type=Path, help='UTF-8 text file to split')
    parser.add_argument('--size', type=int, default=DEFAULT_SIZE, help='target chunk size in characters')
    parser.add_argument('--overlap', type=int, default=DEFAULT_OVERLAP, help='characters of sentence overlap')
    parser.add_argument('--json', action='store_true', help='print chunks as a JSON array')
    return parser


def _print_chunks(chunks: Sequence[str], as_json: bool) -> None:
    if as_json:
        payload = [{'index': number, 'text': chunk} for number, chunk in enumerate(chunks, start=1)]
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return
    for number, chunk in enumerate(chunks, start=1):
        if number > 1:
            print()
            print('---')
            print()
        print(chunk)


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        text = args.path.read_text(encoding='utf-8')
    except OSError as exc:
        print(f'error: cannot read {args.path}: {exc}', file=sys.stderr)
        return 2
    try:
        chunks = chunk_text(text, size=args.size, overlap=args.overlap)
    except ValueError as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 2
    _print_chunks(chunks, args.json)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
