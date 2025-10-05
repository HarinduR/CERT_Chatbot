from __future__ import annotations
import os, re, time, math, yaml
from dataclasses import dataclass
from typing import List, Dict, Any, Optional, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ---------- Data models ----------
@dataclass
class Chunk:
    chunk_id: str
    kb_id: str
    title: str
    url: str
    language: str
    updated_at: str
    text: str

@dataclass
class Answer:
    answer: str
    citations: List[Dict[str, Any]]
    confidence: float
    metadata: Dict[str, Any]

# ---------- Helpers ----------
H1_RE = re.compile(r"^#\s+.+", re.M)
H2_RE = re.compile(r"^##\s+.+", re.M)

def _read(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def _normalize_whitespace(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()

def _split_markdown_sections(md: str) -> List[Tuple[str, str]]:
    """
    Returns list of (section_title, section_text).
    Split by H2 if present; otherwise H1 → end.
    """
    sections: List[Tuple[str, str]] = []
    md = md.strip()
    # Find H2s first
    h2s = list(H2_RE.finditer(md))
    if h2s:
        for i, m in enumerate(h2s):
            start = m.start()
            end = h2s[i+1].start() if i+1 < len(h2s) else len(md)
            block = md[start:end].strip()
            title_line = m.group().lstrip("# ").strip()
            body = block.split("\n", 1)[1] if "\n" in block else ""
            if body.strip():
                sections.append((title_line, body.strip()))
        return sections

    # Fall back to H1 split
    h1s = list(H1_RE.finditer(md))
    if h1s:
        m = h1s[0]
        body = md[m.end():].strip()
        if body:
            sections.append((_normalize_whitespace(m.group().lstrip("# ")), body))
    else:
        sections.append(("Document", md))
    return sections

# ---------- Engine ----------
class RAGEngine:
    def __init__(self, repo_root: str = "."):
        self.repo_root = repo_root
        self.chunks: List[Chunk] = []
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.matrix = None
        self.index_version = "v1"

    # Public: load/refresh index
    def load(self, sources_yaml_path: str = "rag/index/sources.yaml") -> int:
        t0 = time.perf_counter()
        full_path = sources_yaml_path if os.path.isabs(sources_yaml_path) \
            else os.path.join(self.repo_root, sources_yaml_path)
        with open(full_path, "r", encoding="utf-8") as f:
            sources = yaml.safe_load(f) or []

        # Build chunks
        chunks: List[Chunk] = []
        for src in sources:
            raw = _read(os.path.join(self.repo_root, "rag/index", src["path"]))
            secs = _split_markdown_sections(raw)
            for si, (title, body) in enumerate(secs):
                text = _normalize_whitespace(body)
                if len(text) < 40:  # skip tiny
                    continue
                chunk = Chunk(
                    chunk_id=f'{src["kb_id"]}:{si}',
                    kb_id=src["kb_id"],
                    title=src["title"],
                    url=src["url"],
                    language=src["language"],
                    updated_at=src["updated_at"],
                    text=text
                )
                chunks.append(chunk)

        # Vectorize with char n-grams (multilingual friendly)
        vect = TfidfVectorizer(analyzer="char", ngram_range=(3, 5), min_df=1)
        matrix = vect.fit_transform([c.text for c in chunks])

        # Commit
        self.chunks = chunks
        self.vectorizer = vect
        self.matrix = matrix
        self.index_version = f'v1-{len(chunks)}:{int((time.perf_counter()-t0)*1000)}ms'
        return len(chunks)

    # Public: answer a query
    def answer(self, query_text: str, lang: str, top_k: int = 4) -> Answer:
        if not self.vectorizer or self.matrix is None or not self.chunks:
            return Answer(answer="", citations=[], confidence=0.0,
                          metadata={"reason": "index_empty", "index_version": self.index_version})

        qv = self.vectorizer.transform([query_text])
        sims = cosine_similarity(qv, self.matrix)[0]
        # rank
        idxs = sims.argsort()[::-1]
        top = [(i, float(sims[i])) for i in idxs[: max(top_k, 1)] if sims[i] > 0]

        # Prefer same-language chunks among the top; keep simple
        same_lang = [pair for pair in top if self.chunks[pair[0]].language == lang]
        chosen = same_lang if same_lang else top
        if not chosen:
            return Answer(answer="", citations=[], confidence=0.0,
                          metadata={"reason": "no_match", "index_version": self.index_version})

        # Compose brief extract from the best chunk
        best_idx, best_score = chosen[0]
        best_chunk = self.chunks[best_idx]
        extract = best_chunk.text[:500]  # small extract

        citations = [{
            "id": best_chunk.kb_id,
            "title": best_chunk.title,
            "url": best_chunk.url,
            "section": None
        }]

        # Simple confidence: squash cosine score and consider rank spread
        conf = 1 / (1 + math.exp(-5 * (best_score - 0.15)))  # push small scores down

        return Answer(
            answer=extract,
            citations=citations,
            confidence=float(round(conf, 2)),
            metadata={
                "top_k": top_k,
                "retrieval_latency_ms": None,  # fill by caller
                "index_version": self.index_version
            }
        )

# Singleton helper
_engine: Optional[RAGEngine] = None

def get_engine() -> RAGEngine:
    global _engine
    if _engine is None:
        _engine = RAGEngine(repo_root=".")
        _engine.load("rag/index/sources.yaml")
    return _engine
