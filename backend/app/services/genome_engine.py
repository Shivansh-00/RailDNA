from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
import shap
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler

ARCHETYPES = {
    0: "Seasonal Migrant",
    1: "Academic Traveler",
    2: "Work Commuter",
    3: "Class-Upgrader",
    4: "High-Risk Waitlist User",
}


@dataclass
class GenomeModelArtifacts:
    scaler: StandardScaler
    cluster_model: KMeans
    explainer_model: RandomForestClassifier


def train_genome_model(features: pd.DataFrame, n_clusters: int = 5) -> tuple[pd.DataFrame, GenomeModelArtifacts, dict[str, float]]:
    x = features.drop(columns=["user_id"])
    scaler = StandardScaler()
    x_scaled = scaler.fit_transform(x)

    cluster_model = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = cluster_model.fit_predict(x_scaled)

    features = features.copy()
    features["cluster"] = labels
    features["archetype"] = features["cluster"].map(ARCHETYPES).fillna("Emergent Archetype")

    clf = RandomForestClassifier(n_estimators=300, random_state=42)
    clf.fit(x, labels)

    explainer = shap.TreeExplainer(clf)
    shap_values = explainer.shap_values(x)
    if isinstance(shap_values, list):
        raw = np.mean(np.abs(np.stack(shap_values)), axis=(0, 1))
    else:
        raw = np.mean(np.abs(shap_values), axis=(0, 1))
    importances = dict(zip(x.columns.tolist(), raw.tolist()))

    artifacts = GenomeModelArtifacts(scaler=scaler, cluster_model=cluster_model, explainer_model=clf)
    return features, artifacts, importances


def infer_user_archetype(user_features: pd.Series, artifacts: GenomeModelArtifacts) -> dict[str, Any]:
    x = user_features.to_frame().T
    scaled = artifacts.scaler.transform(x)
    cluster = int(artifacts.cluster_model.predict(scaled)[0])
    probs = artifacts.explainer_model.predict_proba(x)[0]
    return {
        "cluster": cluster,
        "archetype": ARCHETYPES.get(cluster, "Emergent Archetype"),
        "confidence": float(probs[cluster]),
    }
