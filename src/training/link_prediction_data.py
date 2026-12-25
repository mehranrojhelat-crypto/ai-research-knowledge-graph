"""Typed edge splitting and negative sampling for knowledge-graph experiments."""
from collections import defaultdict
import random
import torch
from src.database import get_connection


def load_triples():
    with get_connection() as conn:
        rows = conn.execute("""SELECT t.subject_id, t.relation_type_id, t.object_id,
                                     rs.entity_type AS source_type, ro.entity_type AS target_type
                              FROM knowledge_triples t
                              JOIN entities rs ON rs.id=t.subject_id
                              JOIN entities ro ON ro.id=t.object_id
                              ORDER BY t.id""").fetchall()
    return [dict(row) for row in rows]


def split_edges(triples, train_ratio=0.8, valid_ratio=0.1, seed=42):
    """Split edges per relation so each relation is represented when possible."""
    rng = random.Random(seed)
    grouped = defaultdict(list)
    for row in triples:
        grouped[row["relation_type_id"]].append(row)
    train, valid, test = [], [], []
    for rows in grouped.values():
        rng.shuffle(rows)
        n = len(rows)
        if n < 3:
            train.extend(rows)
            continue
        n_train = max(1, int(n * train_ratio))
        n_valid = max(1, int(n * valid_ratio))
        if n_train + n_valid >= n:
            n_train, n_valid = n - 2, 1
        train.extend(rows[:n_train])
        valid.extend(rows[n_train:n_train+n_valid])
        test.extend(rows[n_train+n_valid:])
    return train, valid, test


class TypedNegativeSampler:
    def __init__(self, triples, entities, seed=42):
        self.rng = random.Random(seed)
        self.entities_by_type = defaultdict(list)
        for entity in entities:
            self.entities_by_type[entity["entity_type"]].append(entity["id"])
        self.known = {(t["subject_id"], t["relation_type_id"], t["object_id"]) for t in triples}
        self.relation_types = {}
        for triple in triples:
            self.relation_types[triple["relation_type_id"]] = (triple["source_type"], triple["target_type"])

    def corrupt(self, positives):
        negatives = []
        for row in positives:
            source_type, target_type = self.relation_types[row["relation_type_id"]]
            candidates = self.entities_by_type[target_type]
            if not candidates:
                raise ValueError(f"No candidate entities for type {target_type}")
            negative = None
            for _ in range(50):
                candidate = self.rng.choice(candidates)
                triple = (row["subject_id"], row["relation_type_id"], candidate)
                if candidate != row["object_id"] and triple not in self.known:
                    negative = triple
                    break
            if negative is None:
                # If target corruption is saturated, try source corruption.
                candidates = self.entities_by_type[source_type]
                for _ in range(50):
                    candidate = self.rng.choice(candidates)
                    triple = (candidate, row["relation_type_id"], row["object_id"])
                    if candidate != row["subject_id"] and triple not in self.known:
                        negative = triple
                        break
            if negative is None:
                raise RuntimeError("Could not sample a valid typed negative triple")
            negatives.append(negative)
        return torch.tensor(negatives, dtype=torch.long)


def load_entities():
    with get_connection() as conn:
        return [dict(row) for row in conn.execute("SELECT id,entity_type FROM entities")]
