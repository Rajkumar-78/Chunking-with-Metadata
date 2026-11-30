from pathlib import Path
import json, hashlib, re
from datetime import datetime, timezone

CHUNK_SIZE = 500       
CHUNK_OVERLAP = 75   

def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """Split whitespace-tokenized text into overlapping chunks."""
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Require chunk_size > 0 and 0 <= overlap < chunk_size")
    words = text.split()
    step = chunk_size - overlap
    return [" ".join(words[i:i+chunk_size]) for i in range(0, max(1, len(words) - overlap), step)]

def stable_chunk_id(source_file, unit, chunk_index, content):
    raw = f"{source_file}|{unit}|{chunk_index}|{content}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()

def main():
    source = Path("data/extracted/documents.jsonl")
    if not source.exists():
        raise SystemExit("Copy Task 1 data/extracted/documents.jsonl into data/extracted/ first.")
    output = Path("chunks.jsonl")
    per_doc, lengths = {}, []
    with source.open(encoding="utf-8") as inp, output.open("w", encoding="utf-8") as out:
        for line in inp:
            doc = json.loads(line)
            per_doc[doc["file"]] = 0
            for unit in doc["units"]:
                section = unit["text"].splitlines()[0][:120] if unit["text"] else ""
                for idx, chunk in enumerate(chunk_text(unit["text"])):
                    tokens = len(chunk.split())
                    record = {
                        "id": stable_chunk_id(doc["file"], unit["unit"], idx, chunk),
                        "text": chunk,
                        "metadata": {
                            "source_file": doc["file"], "page": unit["unit"],
                            "section": section,
                            "created_date": datetime.now(timezone.utc).date().isoformat(),
                            "chunk_index": idx, "word_count": tokens,
                            "doc_type": Path(doc["file"]).suffix.lower().lstrip(".")
                        }
                    }
                    out.write(json.dumps(record, ensure_ascii=False) + "\n")
                    per_doc[doc["file"]] += 1
                    lengths.append(tokens)
    print("Chunks per document:")
    for name, count in per_doc.items(): print(f"  {name}: {count}")
    if lengths:
        print(f"Total chunks: {len(lengths)}")
        print(f"Average tokens/chunk: {sum(lengths)/len(lengths):.1f}")
        print(f"Smallest: {min(lengths)} | Largest: {max(lengths)}")
    print(f"Saved {output}")

if __name__ == "__main__":
    main()

