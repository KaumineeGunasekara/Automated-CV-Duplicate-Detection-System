import re
from rapidfuzz import fuzz
from .similarity import similarity_matrix

W_TEXT, W_NAME, W_CONTACT = 0.6, 0.2, 0.2
DUPLICATE_AT, SIMILAR_AT = 85, 60


def name_score(a, b):
    clean = lambda s: re.sub(r"[^a-z\s]", " ", s.lower()).strip()
    a, b = clean(a), clean(b)
    return fuzz.token_set_ratio(a, b) / 100 if a and b else 0.0


def same_phone(a, b):
    # compare the last 9 digits so +94 77 123 4567 matches 077 123 4567
    return bool(a and b and a[-9:] == b[-9:])


def compare_all(records):
    """records: list of dicts with keys id, file, name, email, phone, text"""
    matrix = similarity_matrix([r["text"] for r in records])
    results = []
    for i in range(len(records)):
        for j in range(i + 1, len(records)):
            a, b = records[i], records[j]
            text = float(matrix[i][j])
            name = name_score(a["name"], b["name"])
            email = bool(a["email"] and a["email"] == b["email"])
            phone = same_phone(a["phone"], b["phone"])
            contact = 1.0 if (email or phone) else 0.0
            final = (W_TEXT * text + W_NAME * name + W_CONTACT * contact) * 100
            if email:                      # same email = almost certainly same person
                final = max(final, DUPLICATE_AT)
            label = ("Likely duplicate" if final >= DUPLICATE_AT
                     else "Similar" if final >= SIMILAR_AT else "Not flagged")
            results.append({"a_id": a.get("id"), "b_id": b.get("id"),
                            "a": a["file"], "b": b["file"],
                            "text": text * 100, "name": name * 100,
                            "email": email, "phone": phone,
                            "final": final, "label": label})
    return sorted(results, key=lambda r: r["final"], reverse=True)