"""Train a first TransE baseline. Run after OpenAlex ingestion."""
from collections import defaultdict
import torch
from src.database import get_connection
from src.models.transe import TransE
from src.training.link_prediction_data import load_triples, load_entities, split_edges, TypedNegativeSampler
from src.config import GRAPH_DATA_DIR


def main(epochs=100, embedding_dim=64, learning_rate=1e-3):
    triples = load_triples()
    entities = load_entities()
    if len(triples) < 10:
        raise SystemExit("Not enough triples yet. Download and ingest more OpenAlex records first.")
    train, valid, test = split_edges(triples)
    entity_ids = sorted(e["id"] for e in entities)
    entity_to_idx = {entity_id: idx for idx, entity_id in enumerate(entity_ids)}
    relation_ids = sorted({t["relation_type_id"] for t in triples})
    relation_to_idx = {relation_id: idx for idx, relation_id in enumerate(relation_ids)}
    def encode(rows):
        return torch.tensor([[entity_to_idx[r['subject_id']], relation_to_idx[r['relation_type_id']], entity_to_idx[r['object_id']]] for r in rows], dtype=torch.long)
    train_pos = encode(train)
    # Sampler operates on original database IDs, then remaps to contiguous model IDs.
    sampler = TypedNegativeSampler(triples, entities)
    model = TransE(len(entity_ids), len(relation_ids), embedding_dim)
    optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)
    for epoch in range(1, epochs + 1):
        model.train()
        neg_original = sampler.corrupt(train)
        neg = torch.tensor([[entity_to_idx[h], relation_to_idx[r], entity_to_idx[t]] for h,r,t in neg_original.tolist()], dtype=torch.long)
        optimizer.zero_grad()
        loss = model.loss(train_pos, neg)
        loss.backward()
        optimizer.step()
        with torch.no_grad():
            model.entity.weight.copy_(torch.nn.functional.normalize(model.entity.weight, p=2, dim=1))
        if epoch == 1 or epoch % 10 == 0:
            print(f"Epoch {epoch:03d} | loss={loss.item():.4f}")
    output = GRAPH_DATA_DIR / "transe_baseline.pt"
    torch.save({"model_state_dict": model.state_dict(), "entity_ids": entity_ids,
                "relation_ids": relation_ids, "embedding_dim": embedding_dim}, output)
    print(f"Saved baseline model to {output}")
    print(f"Edges: train={len(train)}, valid={len(valid)}, test={len(test)}")

if __name__ == "__main__":
    main()
