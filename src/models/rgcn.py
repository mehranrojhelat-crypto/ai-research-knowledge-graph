"""A compact R-GCN encoder for homogeneous indexed triples with typed relations."""
import torch
from torch import nn
import torch.nn.functional as F
from torch_geometric.nn import RGCNConv

class RGCNLinkPredictor(nn.Module):
    def __init__(self, num_nodes: int, num_relations: int, hidden_dim: int = 64, num_layers: int = 2):
        super().__init__()
        self.node_embedding = nn.Embedding(num_nodes, hidden_dim)
        self.layers = nn.ModuleList([
            RGCNConv(hidden_dim, hidden_dim, num_relations=num_relations)
            for _ in range(num_layers)
        ])
        self.relation_embedding = nn.Embedding(num_relations, hidden_dim)
        nn.init.xavier_uniform_(self.node_embedding.weight)
        nn.init.xavier_uniform_(self.relation_embedding.weight)

    def encode(self, edge_index: torch.Tensor, edge_type: torch.Tensor):
        x = self.node_embedding.weight
        for layer in self.layers:
            x = F.relu(layer(x, edge_index, edge_type))
        return x

    def score(self, z: torch.Tensor, triples: torch.Tensor):
        head = z[triples[:, 0]]
        relation = self.relation_embedding(triples[:, 1])
        tail = z[triples[:, 2]]
        return (head * relation * tail).sum(dim=-1)
