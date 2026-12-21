import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def preprocess(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def similarity_matrix(texts):
    cleaned = [preprocess(t) for t in texts]
    vec = TfidfVectorizer(stop_words="english")
    tfidf = vec.fit_transform(cleaned)
    return cosine_similarity(tfidf)