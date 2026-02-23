from __future__ import annotations

import pandas as pd
import networkx as nx
from networkx.algorithms.community import greedy_modularity_communities


def build_flow_graph(df: pd.DataFrame) -> nx.DiGraph:
    edges = (
        df.groupby(["source_city", "destination_city"], as_index=False)
        .size()
        .rename(columns={"size": "weight"})
    )
    g = nx.DiGraph()
    for row in edges.itertuples(index=False):
        g.add_edge(row.source_city, row.destination_city, weight=int(row.weight))
    return g


def graph_insights(g: nx.DiGraph) -> dict[str, list]:
    if g.number_of_nodes() == 0:
        return {"migration_hubs": [], "seasonal_corridors": [], "communities": []}

    centrality = nx.betweenness_centrality(g, weight="weight")
    hubs = [n for n, _ in sorted(centrality.items(), key=lambda x: x[1], reverse=True)[:10]]
    corridors = sorted(g.edges(data=True), key=lambda e: e[2]["weight"], reverse=True)[:15]
    undirected = g.to_undirected()
    communities = [sorted(list(c)) for c in greedy_modularity_communities(undirected)]

    return {
        "migration_hubs": hubs,
        "seasonal_corridors": [(a, b) for a, b, _ in corridors],
        "communities": communities,
    }


def detect_dynamic_shift(previous: nx.DiGraph, current: nx.DiGraph, jump_ratio: float = 1.5) -> list[str]:
    alerts: list[str] = []
    for u, v, data in current.edges(data=True):
        current_w = data.get("weight", 0)
        prev_w = previous[u][v]["weight"] if previous.has_edge(u, v) else 0
        if prev_w > 0 and current_w / prev_w >= jump_ratio:
            alerts.append(f"Flow surge: {u}->{v} +{current_w - prev_w}")
        if prev_w == 0 and current_w > 100:
            alerts.append(f"New migration corridor: {u}->{v}")
    return alerts
