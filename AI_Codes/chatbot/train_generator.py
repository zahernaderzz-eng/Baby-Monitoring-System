# train_generator.py
import json
import torch
import torch.optim as optim
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
import numpy as np
from utils import tokenize, load_vocab
from rag_model import Encoder, Decoder, Seq2Seq

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
vocab = load_vocab()
embedding_matrix = np.load("models/fasttext/embedding_matrix.npy")
pretrained_embeddings = torch.tensor(embedding_matrix, dtype=torch.float32)

with open("data/qa_dataset.json", "r", encoding="utf-8") as f:
    all_data = json.load(f)

class QADataset(Dataset):
    def __init__(self, data, vocab, max_len_q=30, max_len_a=50):
        self.data = data
        self.vocab = vocab
        self.max_len_q = max_len_q
        self.max_len_a = max_len_a
    def __len__(self):
        return len(self.data)
    def __getitem__(self, idx):
        item = self.data[idx]
        q_tokens = tokenize(item["question"])[:self.max_len_q-2]
        a_tokens = tokenize(item["answer"])[:self.max_len_a-2]
        q_indices = [self.vocab["<SOS>"]] + [self.vocab.get(t, self.vocab["<UNK>"]) for t in q_tokens] + [self.vocab["<EOS>"]]
        a_indices = [self.vocab["<SOS>"]] + [self.vocab.get(t, self.vocab["<UNK>"]) for t in a_tokens] + [self.vocab["<EOS>"]]
        q_indices = q_indices[:self.max_len_q] + [self.vocab["<PAD>"]] * (self.max_len_q - len(q_indices))
        a_indices = a_indices[:self.max_len_a] + [self.vocab["<PAD>"]] * (self.max_len_a - len(a_indices))
        return torch.tensor(q_indices), torch.tensor(a_indices)

def train_for_language(lang):
    print(f"Training generator for {lang}...")
    data = [item for item in all_data if item["language"] == lang]
    if len(data) == 0:
        print(f"No data for {lang}, skipping.")
        return
    dataset = QADataset(data, vocab)
    dataloader = DataLoader(dataset, batch_size=32, shuffle=True)

    embed_dim = 100
    hidden_dim = 256
    vocab_size = len(vocab)

    encoder = Encoder(vocab_size, embed_dim, hidden_dim, pretrained_embeddings)
    decoder = Decoder(vocab_size, embed_dim, hidden_dim, pretrained_embeddings)
    model = Seq2Seq(encoder, decoder, device).to(device)

    optimizer = optim.Adam(model.parameters(), lr=0.001)
    criterion = nn.CrossEntropyLoss(ignore_index=vocab["<PAD>"])

    for epoch in range(20):
        total_loss = 0
        model.train()
        for src, trg in dataloader:
            src, trg = src.to(device), trg.to(device)
            optimizer.zero_grad()
            output = model(src, trg, teacher_forcing_ratio=0.5)
            output = output[:, 1:].reshape(-1, output.shape[-1])
            trg = trg[:, 1:].reshape(-1)
            loss = criterion(output, trg)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
        print(f"{lang} - Epoch {epoch+1}, Loss: {total_loss/len(dataloader):.4f}")

    torch.save(model.state_dict(), f"models/generator_{lang}.pt")
    print(f"✅ Generator for {lang} saved.")

if __name__ == "__main__":
    train_for_language("en")
    train_for_language("ar")