# rag_model.py
import torch
import torch.nn as nn
import torch.nn.functional as F
import random

# -----------------------------
# Encoder
# -----------------------------
class Encoder(nn.Module):
    def __init__(self, vocab_size, embed_dim, hidden_dim, pretrained_embeddings, dropout=0.5):
        super().__init__()
        self.hidden_dim = hidden_dim
        # Embedding layer with pretrained embeddings
        self.embedding = nn.Embedding.from_pretrained(pretrained_embeddings, padding_idx=0, freeze=False)
        # Bidirectional LSTM
        self.lstm = nn.LSTM(embed_dim, hidden_dim, batch_first=True, bidirectional=True)
        # Project bidirectional hidden to single hidden
        self.fc_h = nn.Linear(hidden_dim*2, hidden_dim)
        self.fc_c = nn.Linear(hidden_dim*2, hidden_dim)
        self.dropout = nn.Dropout(dropout)

    def forward(self, src):
        """
        src: (batch, src_len)
        returns: encoder_outputs, hidden, cell
        """
        embedded = self.dropout(self.embedding(src))  # (batch, src_len, embed_dim)
        outputs, (hidden, cell) = self.lstm(embedded)  # hidden: (2, batch, hidden)
        # Combine bidirectional hidden
        hidden = torch.cat((hidden[-2,:,:], hidden[-1,:,:]), dim=1)  # (batch, hidden*2)
        cell = torch.cat((cell[-2,:,:], cell[-1,:,:]), dim=1)
        # Project to hidden_dim
        hidden = torch.tanh(self.fc_h(hidden))  # (batch, hidden)
        cell = torch.tanh(self.fc_c(cell))
        return outputs, hidden, cell  # encoder_outputs: (batch, src_len, hidden*2)

# -----------------------------
# Decoder
# -----------------------------
class Decoder(nn.Module):
    def __init__(self, vocab_size, embed_dim, hidden_dim, pretrained_embeddings, dropout=0.5):
        super().__init__()
        self.hidden_dim = hidden_dim
        self.embedding = nn.Embedding.from_pretrained(pretrained_embeddings, padding_idx=0, freeze=False)
        # LSTM input: embedded + context (from attention)
        self.lstm = nn.LSTM(embed_dim + hidden_dim*2, hidden_dim, batch_first=True)
        # Output: concat hidden + context + embedded
        self.fc_out = nn.Linear(hidden_dim*3 + embed_dim, vocab_size)

        self.dropout = nn.Dropout(dropout)
        # Attention projection
        self.attn_proj = nn.Linear(hidden_dim*2, hidden_dim)

    def forward(self, input, hidden, cell, encoder_outputs):
        """
        input: (batch) current token
        hidden, cell: (batch, hidden)
        encoder_outputs: (batch, src_len, hidden*2)
        returns: pred, hidden, cell
        """
        input = input.unsqueeze(1)  # (batch, 1)
        embedded = self.dropout(self.embedding(input))  # (batch, 1, embed_dim)

        # Attention
        hidden_expanded = hidden.unsqueeze(1)  # (batch, 1, hidden)
        encoder_proj = self.attn_proj(encoder_outputs)  # (batch, src_len, hidden)
        energy = torch.bmm(hidden_expanded, encoder_proj.transpose(1,2))  # (batch, 1, src_len)
        attention = F.softmax(energy, dim=2)  # (batch, 1, src_len)
        context = torch.bmm(attention, encoder_outputs)  # (batch, 1, hidden*2)

        # LSTM input: embedded + context
        rnn_input = torch.cat((embedded, context), dim=2)  # (batch, 1, embed+context)
        output, (hidden, cell) = self.lstm(rnn_input, (hidden.unsqueeze(0), cell.unsqueeze(0)))
        hidden = hidden.squeeze(0)
        cell = cell.squeeze(0)
        output = output.squeeze(1)  # (batch, hidden)

        # Prediction
        pred = self.fc_out(torch.cat((output, context.squeeze(1), embedded.squeeze(1)), dim=1))
        return pred, hidden, cell

# -----------------------------
# Seq2Seq
# -----------------------------
class Seq2Seq(nn.Module):
    def __init__(self, encoder, decoder, device):
        super().__init__()
        self.encoder = encoder
        self.decoder = decoder
        self.device = device

    def forward(self, src, trg, teacher_forcing_ratio=0.5):
        """
        src: (batch, src_len)
        trg: (batch, trg_len)
        """
        batch_size = src.shape[0]
        trg_len = trg.shape[1]
        vocab_size = self.decoder.fc_out.out_features

        outputs = torch.zeros(batch_size, trg_len, vocab_size).to(self.device)
        encoder_outputs, hidden, cell = self.encoder(src)

        # First input is <SOS> token
        input = trg[:, 0]

        for t in range(1, trg_len):
            output, hidden, cell = self.decoder(input, hidden, cell, encoder_outputs)
            outputs[:, t, :] = output
            teacher_force = random.random() < teacher_forcing_ratio
            top1 = output.argmax(1)
            input = trg[:, t] if teacher_force else top1

        return outputs
