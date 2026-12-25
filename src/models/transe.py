"""Minimal TransE baseline for knowledge-graph link prediction."""
import torch
from torch import nn

class TransE(nn.Module):
    def __init__(self, num_entities: int, num_relations: int, embedding_dim: int = 64, margin: float = 1.0):
        super().__init__()
        self.entity = nn.Embedding(num_entities, embedding_dim)
        self.relation = nn.Embedding(num_relations, embedding_dim)
        self.margin = margin
        nn.init.xavier_uniform_(self.entity.weight)
        nn.init.xavier_uniform_(self.relation.weight)

    def score(self, triples: torch.Tensor) -> torch.Tensor:
        h = self.entity(triples[:, 0])
        r = self.relation(triples[:, 1])
        t = self.entity(triples[:, 2])
        return torch.linalg.vector_norm(h + r - t, ord=1, dim=1)

    def loss(self, positive: torch.Tensor, negative: torch.Tensor) -> torch.Tensor:
        return torch.relu(self.margin + self.score(positive) - self.score(negative)).mean()
