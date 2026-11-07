# Task 2 - chunking and semantic suggestions
import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer



class Retriever:
    def __init__(self, records, backend="tfidf"):
        if not records or any(not r["text"].strip() for r in records):
            raise ValueError("Provide nonempty records")
        self.records, self.backend = records, backend
        texts = [r["text"] for r in records]
        if backend == "tfidf":
            self.vectorizer = TfidfVectorizer()
            self.matrix = self.vectorizer.fit_transform(texts)
        elif backend == "embedding":
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(
                "sentence-transformers/all-MiniLM-L6-v2", device="cpu")
            self.check_length(texts)
            self.matrix = self.model.encode(texts, normalize_embeddings=True)
        else:
            raise ValueError("Use tfidf or embedding")

    def check_length(self, texts):
        for text in texts:
            n = len(self.model.tokenizer(text, truncation=False)["input_ids"])
            if n > self.model.max_seq_length:
                raise ValueError("Input exceeds encoder token limit")

    def search(self, query, k=3, filters=None):
        if not query.strip() or k <= 0:
            return []
        if self.backend == "tfidf":
            q = self.vectorizer.transform([query])
            if q.nnz == 0:
                return []
            scores = (q @ self.matrix.T).toarray()[0]
        else:
            self.check_length([query])
            q = self.model.encode([query], normalize_embeddings=True)[0]
            scores = self.matrix @ q
        allowed = [i for i, r in enumerate(self.records)
                   if all(r.get(key) == v for key, v in (filters or {}).items())]
        ranked = sorted(allowed, key=lambda i: (-float(scores[i]), i))
        return [(self.records[i], float(scores[i])) for i in ranked[:k]]



def word_spans(text):
    return [(m.start(), m.end()) for m in re.finditer(r"\S+", text)]


def windows(text, size=40, overlap=10, offset=0):
    if size <= 0 or not 0 <= overlap < size:
        raise ValueError("Require size > 0 and 0 <= overlap < size")
    spans = word_spans(text)
    result = []
    for i in range(0, len(spans), size - overlap):
        j = min(i + size, len(spans))
        result.append((offset + spans[i][0], offset + spans[j - 1][1]))
        if j == len(spans):
            break
    return result


def sentence_chunks(text, size=40):
    if size <= 0:
        raise ValueError("size must be positive")
    cuts = [0] + [m.end() for m in re.finditer(r"[.!?]\s+", text)] + [len(text)]
    out, pending, count = [], None, 0
    for a, b in zip(cuts, cuts[1:]):
        n = len(text[a:b].split())
        if not n:
            continue
        if n > size:  # long sentence -> fallback windows
            if pending is not None:
                out.append(pending)
            out.extend(windows(text[a:b], size, 0, a))
            pending, count = None, 0
        elif pending is not None and count + n <= size:
            pending, count = (pending[0], b), count + n
        else:
            if pending is not None:
                out.append(pending)
            pending, count = (a, b), n
    if pending is not None:
        out.append(pending)
    return out


def make_chunks(docs, strategy):
    result = []
    for doc_id, text in docs.items():
        if strategy == "sentence":
            spans = sentence_chunks(text)
        else:
            spans = windows(text, 40, int(strategy))
        for i, (a, b) in enumerate(spans):
            result.append(dict(id=f"{doc_id}:{i}", doc=doc_id, start=a, end=b,
                               text=text[a:b]))
    return result


DOCS = {
 "late_v2": "Assessment Rules, Version 2. All assignments are submitted through the learning portal before the stated deadline. Late submission is normally penalized by ten percent for every day after the deadline. Illness extensions require medical evidence before the deadline. The coordinator reviews every request and replies within two working days. Extensions are not granted for technical problems that could have been avoided by uploading early, and the portal keeps a timestamp of every upload so that disputes can be resolved fairly when a student believes the system recorded the wrong time for a file that was sent close to the closing hour. Group projects follow the same deadline for every member. Plagiarism is reported to the examination office and may lead to a zero mark. Students should keep a copy of every submitted file until final grades are published. Marks are released two weeks after the deadline unless the coordinator announces otherwise in class. Re-checking requests must be made within one week of the result.",
 "password": "IT Help Desk Guide. A forgotten password can be reset using the recovery link on the login page. The link is sent to the registered university email address and expires after thirty minutes. Never share recovery codes with anyone, including staff members who claim to work for the help desk. If the university email is also unavailable, the student must visit the IT counter with a student card, where the identity is checked before the account is unlocked and a temporary password is issued for the first login. Accounts are locked automatically after five failed login attempts and unlock again after fifteen minutes. Wi-Fi access uses the same credentials as the portal, so a password change also applies to wireless login on all devices. Passwords must contain at least ten characters and should not include a course code such as CS4944. The help desk is open from nine to five on working days and urgent problems can be reported to help@example.com.",
 "remote_v3": "Workplace Policy, Version 3. Employees may request remote work with manager approval. Contractors can work remotely only if the signed contract permits it. Employee rules do not apply to contractors. Requests are reviewed by the human resources office, which keeps a record of every approval and informs the department head about the dates that were agreed with the employee. Remote work is normally limited to three days per week so that teams can still meet in the office for planning sessions, training and reviews, and the limit may be reduced when a project has a critical deadline or when the employee has not completed the mandatory security training. Company laptops must be used for all work and personal devices are not allowed to store customer data. Employees must be reachable during core hours from ten to three. Equipment problems are reported to the IT help desk. Expenses for home internet are not reimbursed.",
}

# rule + exception text that should stay in one chunk
EVID = {
 "late_v2": "Illness extensions require medical evidence before the deadline.",
 "password": "A forgotten password can be reset using the recovery link on the login page.",
 "remote_v3": "Contractors can work remotely only if the signed contract permits it. Employee rules do not apply to contractors.",
}

if __name__ == "__main__":
    # ---- edge case tests
    assert windows("") == []
    assert windows("short text") == [(0, 10)]
    assert sentence_chunks("") == []
    try:
        windows("a b", 2, 2)
        print("invalid overlap NOT rejected")
    except ValueError:
        print("invalid overlap rejected: ok")
    long = " ".join(["word"] * 95) + "."
    parts = sentence_chunks(long)
    print("95-word sentence ->", len(parts), "chunks")
    assert all(len(long[a:b].split()) <= 40 for a, b in parts)
    print("short doc:", sentence_chunks("Reset your password. Keep codes private."))
    ab = "Dr. Khan approved it. See Fig. 2 for details."
    print("abbreviation test:", [ab[a:b] for a, b in sentence_chunks(ab, 3)])

    # ---- comparison
    for d, t in DOCS.items():
        print(d, "words:", len(t.split()))
    total = sum(len(t.split()) for t in DOCS.values())
    print("\nstrategy  chunks  avg_words  duplicate_words  rule+exception kept whole")
    for s in ["0", "10", "sentence"]:
        ch = make_chunks(DOCS, s)
        for c in ch:
            assert c["text"] == DOCS[c["doc"]][c["start"]:c["end"]]
        emitted = sum(len(c["text"].split()) for c in ch)
        kept = sum(any(c["doc"] == d and e in c["text"] for c in ch)
                   for d, e in EVID.items())
        print(f"{s:9} {len(ch):6} {emitted/len(ch):10.1f} {emitted-total:15} {kept}/{len(EVID)}")

    # ---- semantic suggestions vs tfidf
    recs = make_chunks(DOCS, "sentence")
    queries = ["How can I regain access to my account?",
               "Is it okay for outside workers to be at home?",
               "I was sick, can I hand it in late?"]
    for backend in ["tfidf", "embedding"]:
        try:
            eng = Retriever(recs, backend)
        except Exception as e:
            print("\nbackend", backend, "skipped:", e)
            continue
        print("\nbackend:", backend)
        for q in queries:
            print(" Q:", q)
            for r, sc in eng.search(q, 2):
                print("   ", r["id"], f"{sc:.3f}", r["start"], r["end"], "|", r["text"])
