from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from app.core.config import get_settings

settings = get_settings()


class ModelRegistryService:
    def __init__(self, root_dir: str | None = None):
        self.root = Path(root_dir or settings.model_dir)
        self.root.mkdir(parents=True, exist_ok=True)

    def register(self, model_name: str, version: str, artifact_bytes: bytes, metadata: dict[str, Any]) -> dict[str, Any]:
        model_dir = self.root / model_name / version
        model_dir.mkdir(parents=True, exist_ok=True)

        artifact_path = model_dir / "artifact.bin"
        artifact_path.write_bytes(artifact_bytes)

        enriched = {
            **metadata,
            "model_name": model_name,
            "version": version,
            "artifact_path": str(artifact_path),
            "registered_at": datetime.utcnow().isoformat(),
            "dataset_snapshot_hash": metadata.get("dataset_snapshot_hash", hashlib.sha256(artifact_bytes).hexdigest()),
        }
        (model_dir / "metadata.json").write_text(json.dumps(enriched, indent=2))
        return enriched

    def get_metadata(self, model_name: str, version: str) -> dict[str, Any]:
        return json.loads((self.root / model_name / version / "metadata.json").read_text())

    def rollback_target(self, model_name: str, to_version: str) -> dict[str, Any]:
        return self.get_metadata(model_name, to_version)
