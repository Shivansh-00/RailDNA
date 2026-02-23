import hashlib


def anonymize_user_id(user_id: str, salt: str = "raildna") -> str:
    return hashlib.sha256(f"{salt}:{user_id}".encode()).hexdigest()


def k_anonymity_filter(count: int, threshold: int = 10) -> bool:
    return count >= threshold


def deletion_tombstone(user_id: str) -> dict[str, str]:
    return {"deleted_user": anonymize_user_id(user_id), "status": "erased"}


def export_user_data(user_id: str) -> dict:
    return {
        "user_id": anonymize_user_id(user_id),
        "travel_profile": {},
        "feature_vectors": [],
        "mobility_scores": [],
    }
