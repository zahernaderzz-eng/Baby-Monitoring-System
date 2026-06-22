# build_retrieval.py
import json
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from gensim.models.fasttext import FastText
import pickle
import os
from utils import tokenize

with open("data/qa_dataset.json", "r", encoding="utf-8") as f:
    data = json.load(f)

questions = [item["question"] for item in data]
ids = [item["id"] for item in data]

tfidf_vectorizer = TfidfVectorizer(tokenizer=tokenize, lowercase=True)
tfidf_matrix = tfidf_vectorizer.fit_transform(questions)
os.makedirs("models/retrieval", exist_ok=True)
with open("models/retrieval/tfidf_vectorizer.pkl", "wb") as f:
    pickle.dump(tfidf_vectorizer, f)
with open("models/retrieval/tfidf_matrix.pkl", "wb") as f:
    pickle.dump(tfidf_matrix, f)

ft_model = FastText.load("models/fasttext/fasttext.model")
def question_to_embedding(q):
    tokens = tokenize(q)
    vectors = [ft_model.wv[t] for t in tokens if t in ft_model.wv]
    return np.mean(vectors, axis=0) if vectors else np.zeros(ft_model.vector_size)

embeddings = np.array([question_to_embedding(q) for q in questions])
np.save("models/retrieval/embeddings.npy", embeddings)

with open("models/retrieval/metadata.pkl", "wb") as f:
    pickle.dump({"ids": ids, "questions": questions, "data": data}, f)
print("✅ Retrieval indexes built.")