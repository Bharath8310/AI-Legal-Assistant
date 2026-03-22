import re
import json
from pathlib import Path
import fitz  # PyMuPDF


BASE_DIR = Path(__file__).resolve().parent
CORPUS_DIR = BASE_DIR / "corpus"
PROCESSED_DIR = CORPUS_DIR / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


# ---------- PDF TEXT EXTRACTION ----------
def extract_pdf_text(pdf_path: Path) -> str:
    text_parts = []
    with fitz.open(pdf_path) as doc:
        for page in doc:
            txt = page.get_text()
            text_parts.append(txt)
    return "\n".join(text_parts)


# ---------- CONSTITUTION PARSER (ROBUST) ----------
def parse_constitution(text: str):
    """
    Splits Constitution by Article in BOTH formats:
    1) Article 21A
    2) 239A.
    """

    # Normalize spacing
    text = re.sub(r"\r", "\n", text)

    # Match either:
    # Article 21A
    # 239A.
    article_pattern = re.compile(
        r"(Article\s+\d+[A-Z]?|^\d+[A-Z]?\.)",
        re.MULTILINE
    )

    matches = list(article_pattern.finditer(text))

    chunks = []

    for i in range(len(matches)):
        start = matches[i].start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)

        article_block = text[start:end].strip()

        # Extract article number
        num_match = re.search(r"(\d+[A-Z]?)", article_block)
        if not num_match:
            continue

        article_num = num_match.group(1)

        # Extract title (first non-empty line after heading)
        lines = [l.strip() for l in article_block.splitlines() if l.strip()]
        title = lines[1] if len(lines) > 1 else ""

        chunks.append({
            "source": "Constitution",
            "section": article_num,
            "title": title,
            "text": article_block
        })

    return chunks


# ---------- IPC PARSER (ROBUST) ----------
def parse_ipc(text: str):
    """
    Final robust IPC section splitter.
    Detects only real section headers.
    """

    text = re.sub(r"\r", "\n", text)

    # Candidate section lines
    section_pattern = re.compile(
        r"^\s*(\d+[A-Z]?)\.\s+(.+)",
        re.MULTILINE
    )

    matches = list(section_pattern.finditer(text))
    chunks = []

    for i in range(len(matches)):
        sec_num = matches[i].group(1)
        title_candidate = matches[i].group(2).strip()

        # ---------- FILTERS ----------
        # Skip Illustration / Examples / short titles
        if len(title_candidate) < 10:
            continue
        if title_candidate.lower().startswith("illustration"):
            continue
        if title_candidate.lower().startswith("example"):
            continue

        start = matches[i].start()

        # Find next valid section match
        j = i + 1
        while j < len(matches):
            next_title = matches[j].group(2).strip()
            if len(next_title) >= 10 and not next_title.lower().startswith(("illustration", "example")):
                break
            j += 1

        end = matches[j].start() if j < len(matches) else len(text)

        sec_block = text[start:end].strip()
        lines = [l.strip() for l in sec_block.splitlines() if l.strip()]
        title = lines[0] if lines else ""

        chunks.append({
            "source": "IPC",
            "section": sec_num,
            "title": title,
            "text": sec_block
        })

    return chunks


# ---------- INGESTION ----------
def ingest_pdf(pdf_name: str):
    pdf_path = CORPUS_DIR / pdf_name
    print(f"Processing {pdf_name}...")

    raw_text = extract_pdf_text(pdf_path)

    if "Constitution" in pdf_name:
        chunks = parse_constitution(raw_text)
        out_file = PROCESSED_DIR / "Constitution_chunks.json"

    elif "IPC" in pdf_name:
        chunks = parse_ipc(raw_text)
        out_file = PROCESSED_DIR / "IPC_chunks.json"

    else:
        print(f"Unknown document type: {pdf_name}")
        return

    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=2, ensure_ascii=False)

    print(f"Saved {len(chunks)} chunks → {out_file}")


# ---------- MAIN ----------
if __name__ == "__main__":
    ingest_pdf("Constitution.pdf")
    ingest_pdf("IPC_186045.pdf")