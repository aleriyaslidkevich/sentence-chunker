# sentence-chunker

Splits long notes into overlapping chunks that end on sentence boundaries. Useful for feeding local language models without cutting sentences in half.

```sh
python -m src.chunker notes.txt --size 1200 --overlap 150
```

Output chunks are separated by `---` lines. Pass `--json` to print a JSON array with chunk indexes.

Run the test suite with `python -m unittest discover -s tests`.
