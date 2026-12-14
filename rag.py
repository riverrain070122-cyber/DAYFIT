from pathlib import Path
import re
from collections import Counter

DOC_DIR = Path(__file__).parent / "docs"

def make_chunks(text, source, size=420):
    pages = re.split(r"(?=페이지\s+\d+)", text)
    chunks = []
    for page in pages:
        if not page.strip():
            continue
        match = re.search(r"페이지\s+(\d+)", page)
        page_no = match.group(1) if match else "웹페이지"
        body = re.sub(r"페이지\s+\d+", "", page).strip()
        stride = max(1, size - 80)
        for start in range(0, len(body), stride):
            part = body[start:start + size].strip()
            if part:
                chunks.append({"text": part, "source": source, "page": page_no})
            if start + size >= len(body):
                break
    return chunks

def build_index():
    index = []
    for path in sorted(DOC_DIR.glob("*.txt")):
        index.extend(make_chunks(path.read_text(encoding="utf-8"), path.name))
    return index

def search_travel_docs(question, top_k=4):
    terms = set(re.findall(r"[가-힣A-Za-z0-9]+", question.lower()))
    index = build_index()
    tokenized = [re.findall(r"[가-힣A-Za-z0-9]+", chunk["text"].lower()) for chunk in index]
    doc_frequency = Counter(term for words in tokenized for term in set(words))
    ranked = []
    for chunk, words in zip(index, tokenized):
        counts = Counter(words)
        # Rare query terms carry more weight than frequent city/guide words.
        score = sum(counts[term] * (1 + (len(index) / (1 + doc_frequency[term])))
                    for term in terms if term in counts)
        if score:
            ranked.append((score, chunk))
    ranked.sort(key=lambda pair: (-pair[0], pair[1]["source"], str(pair[1]["page"])))
    return [chunk for _, chunk in ranked[:max(0, top_k)]]
