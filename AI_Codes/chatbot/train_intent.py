# train_intent.py
import json
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
from utils import tokenize, load_vocab
from intent_model import IntentClassifier

vocab = load_vocab()
with open("data/qa_dataset.json", "r", encoding="utf-8") as f:
    data = json.load(f)

intent_list = sorted(set(item["intent"] for item in data))
intent2idx = {intent: i for i, intent in enumerate(intent_list)}
with open("models/intent2idx.json", "w") as f:
    json.dump(intent2idx, f)

class IntentDataset(Dataset):
    def __init__(self, data, vocab, intent2idx, max_len=50):
        self.data = data
        self.vocab = vocab
        self.intent2idx = intent2idx
        self.max_len = max_len
    def __len__(self):
        return len(self.data)
    def __getitem__(self, idx):
        item = self.data[idx]
        tokens = tokenize(item["question"])[:self.max_len]
        indices = [self.vocab.get(t, self.vocab["<UNK>"]) for t in tokens]
        indices += [self.vocab["<PAD>"]] * (self.max_len - len(indices))
        label = self.intent2idx[item["intent"]]
        return torch.tensor(indices), torch.tensor(label)

dataset = IntentDataset(data, vocab, intent2idx)
dataloader = DataLoader(dataset, batch_size=32, shuffle=True)

pretrained_embeddings = torch.tensor(np.load("models/fasttext/embedding_matrix.npy"), dtype=torch.float32)
model = IntentClassifier(len(vocab), 100, 128, len(intent_list), pretrained_embeddings)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)
criterion = nn.CrossEntropyLoss()
optimizer = optim.Adam(model.parameters(), lr=0.001)

for epoch in range(10):
    total_loss = 0
    for inputs, labels in dataloader:
        inputs, labels = inputs.to(device), labels.to(device)
        optimizer.zero_grad()
        loss = criterion(model(inputs), labels)
        loss.backward()
        optimizer.step()
        total_loss += loss.item()
    print(f"Epoch {epoch+1}, Loss: {total_loss/len(dataloader):.4f}")

torch.save(model.state_dict(), "models/intent_classifier.pt")
print("✅ Intent classifier trained.")