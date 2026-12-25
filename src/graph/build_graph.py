"""Export the relational knowledge graph to a PyTorch Geometric HeteroData object."""
import json
from collections import defaultdict
from pathlib import Path
import torch
from torch_geometric.data import HeteroData
from src.database import get_connection
from src.config import GRAPH_DATA_DIR


def build_heterodata(output_path: Path | None = None) -> HeteroData:
    output_path = output_path or GRAPH_DATA_DIR / "ai_research_kg.pt"
    data = HeteroData()
    with get_connection() as conn:
        entities = conn.execute("SELECT id,entity_type,canonical_name,description FROM entities ORDER BY id").fetchall()
        triples = conn.execute("""SELECT t.subject_id,t.object_id,r.relation_name,es.entity_type AS source_type,
                                 eo.entity_type AS target_type FROM knowledge_triples t
                                 JOIN relation_types r ON r.id=t.relation_type_id
                                 JOIN entities es ON es.id=t.subject_id JOIN entities eo ON eo.id=t.object_id""").fetchall()
    by_type = defaultdict(list)
    id_map = {}
    for row in entities:
        by_type[row["entity_type"]].append(row)
    for node_type, rows in by_type.items():
        for idx, row in enumerate(rows):
            id_map[row["id"]] = (node_type, idx)
        data[node_type].num_nodes = len(rows)
        # Initial features are identity-free placeholders; replace with text embeddings in a later phase.
        data[node_type].x = torch.ones((len(rows), 1), dtype=torch.float)
    edge_groups = defaultdict(list)
    for triple in triples:
        src_type, src_idx = id_map[triple["subject_id"]]
        dst_type, dst_idx = id_map[triple["object_id"]]
        edge_groups[(src_type, triple["relation_name"].lower(), dst_type)].append((src_idx, dst_idx))
    for edge_type, pairs in edge_groups.items():
        data[edge_type].edge_index = torch.tensor(pairs, dtype=torch.long).t().contiguous()
    metadata = {"node_types": list(by_type), "edge_types": [list(x) for x in edge_groups],
                "entity_id_map": {str(k): list(v) for k,v in id_map.items()}}
    output_path.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"data": data, "metadata": metadata}, output_path)
    output_path.with_suffix(".metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return data


if __name__ == "__main__":
    graph = build_heterodata()
    print(graph)
