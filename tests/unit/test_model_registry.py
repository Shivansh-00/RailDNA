from backend.app.services.model_registry import ModelRegistryService


def test_registry_roundtrip(tmp_path):
    registry = ModelRegistryService(str(tmp_path))
    meta = registry.register("genome", "v1", b"weights", {"accuracy": 0.9, "hyperparameters": {"k": 5}})
    assert meta["version"] == "v1"
    fetched = registry.get_metadata("genome", "v1")
    assert fetched["accuracy"] == 0.9
