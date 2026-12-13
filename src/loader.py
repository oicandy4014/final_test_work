import re
from pathlib import Path


def load_text(file_path: str) -> str:
    """TXT, Markdown 또는 텍스트 PDF를 읽어 정제한다."""
    path = Path(file_path)
    extension = path.suffix.lower()

    if extension in {".txt", ".md"}:
        text = path.read_text(encoding="utf-8-sig")
    elif extension == ".pdf":
        from pypdf import PdfReader

        text = "\n\n".join(
            page.extract_text() or "" for page in PdfReader(path).pages
        )
    else:
        raise ValueError(f"지원하지 않는 확장자: {extension or '(없음)'}")

    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"\n(?:[ \t]*\n)+", "\n\n", text).strip()
    if not text:
        raise ValueError("읽을 수 있는 텍스트가 없습니다. 스캔 PDF는 OCR이 필요합니다.")
    return text


def chunk_text(text: str, max_chars: int = 800, overlap: int = 100) -> list[str]:
    """단락·문장·공백 순으로 경계를 찾아 최대 max_chars자씩 분할한다."""
    if max_chars <= 0 or not 0 <= overlap < max_chars:
        raise ValueError("max_chars > 0, 0 <= overlap < max_chars 조건이 필요합니다.")

    text = text.strip()
    chunks = []
    start = 0
    while start < len(text):
        limit = min(start + max_chars, len(text))
        end = limit
        if limit < len(text):
            earliest = start + max(max_chars // 2, overlap + 1)
            for pattern in (r"\n\n", r"[.!?。！？](?=\s)", r"\s"):
                boundaries = [
                    start + match.end()
                    for match in re.finditer(pattern, text[start:limit])
                    if start + match.end() >= earliest
                ]
                if boundaries:
                    end = boundaries[-1]
                    break

        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == len(text):
            break

        start = end - overlap
        if overlap and not text[start - 1].isspace() and not text[start].isspace():
            boundary = re.search(r"\s+", text[start:end])
            if boundary and start + boundary.end() < end:
                start += boundary.end()

    return chunks
