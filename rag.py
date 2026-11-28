"""Tiny RAG layer: TF-IDF retrieval over the hospital info documents (no external packages)."""
import json
import math
import re
from collections import Counter

INFO_FILE = "hospital_info.json"


def _tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())


class HospitalKnowledgeBase:
    def __init__(self, path=INFO_FILE):
        with open(path, encoding="utf-8") as f:
            self.raw = json.load(f)
        self.chunks = []  # each chunk: {dept, kind, text}
        for kind in ("intake_instructions", "what_to_bring"):
            self.chunks.append({"dept": "ALL", "kind": kind,
                                "text": self.raw["hospital_wide"][kind]})
        for dept, d in self.raw["departments"].items():
            for kind in ("intake_instructions", "what_to_bring"):
                self.chunks.append({"dept": dept, "kind": kind, "text": d[kind]})
        self._build_index()

    def _build_index(self):
        docs = [Counter(_tokens(c["dept"] + " " + c["kind"].replace("_", " ") + " " + c["text"]))
                for c in self.chunks]
        df = Counter()
        for d in docs:
            df.update(d.keys())
        n = len(docs)
        self.idf = {t: math.log((n + 1) / (c + 1)) + 1 for t, c in df.items()}
        self.vectors = [self._vec(d) for d in docs]

    def _vec(self, counts):
        v = {t: c * self.idf.get(t, 1.0) for t, c in counts.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {t: x / norm for t, x in v.items()}

    def retrieve(self, query, dept=None, top_k=4):
        """Return top chunks for the query; restricted to a department (plus hospital-wide)."""
        q = self._vec(Counter(_tokens(query)))
        scored = []
        for chunk, vec in zip(self.chunks, self.vectors):
            if dept and chunk["dept"] not in (dept, "ALL"):
                continue
            score = sum(w * vec.get(t, 0.0) for t, w in q.items())
            scored.append((score, chunk))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [c for _, c in scored[:top_k]]

    def department_names(self):
        return list(self.raw["departments"].keys())

    def department_keywords(self):
        return {d: v["keywords"] for d, v in self.raw["departments"].items()}

    def slot_times(self, dept):
        return self.raw["departments"][dept]["slot_times"]
