# preprocess.py
import json
import numpy as np
from gensim.models.fasttext import FastText
from collections import Counter
import os
from utils import tokenize

with open("data/qa_dataset.json", "r", encoding="utf-8") as f:
    data = json.load(f)

corpus = []
for item in data:
    corpus.extend(tokenize(item["question"]))
    corpus.extend(tokenize(item["answer"]))

word_counts = Counter(corpus)
special_tokens = ["<PAD>", "<UNK>", "<SOS>", "<EOS>"]
vocab = {token: idx for idx, token in enumerate(special_tokens)}
for word, _ in word_counts.most_common():
    if word not in vocab:
        vocab[word] = len(vocab)

os.makedirs("data", exist_ok=True)
with open("data/vocab.json", "w", encoding="utf-8") as f:
    json.dump(vocab, f, ensure_ascii=False, indent=2)

# تدريب FastText
sentences = [tokenize(item["question"]) + tokenize(item["answer"]) for item in data]
os.makedirs("models/fasttext", exist_ok=True)
ft_model = FastText(sentences, vector_size=100, window=5, min_count=1, workers=4)
ft_model.save("models/fasttext/fasttext.model")

# مصفوفة embeddings
embedding_dim = 100
embedding_matrix = np.zeros((len(vocab), embedding_dim))
for word, idx in vocab.items():
    if word in ft_model.wv:
        embedding_matrix[idx] = ft_model.wv[word]
    else:
        embedding_matrix[idx] = np.random.normal(size=(embedding_dim,))

np.save("models/fasttext/embedding_matrix.npy", embedding_matrix)
print(f"✅ Vocabulary size: {len(vocab)}")