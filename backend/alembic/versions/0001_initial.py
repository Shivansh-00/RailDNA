"""initial schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-02-23
"""

from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("email", sa.String(length=255), nullable=False, unique=True),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("role", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_users_email", "users", ["email"])

    op.create_table(
        "travel_profiles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("archetype", sa.String(length=128), nullable=False),
        sa.Column("route_diversity", sa.Integer(), nullable=True),
        sa.Column("emergency_ratio", sa.Float(), nullable=True),
        sa.Column("waitlist_ratio", sa.Float(), nullable=True),
        sa.Column("class_upgrade_trend", sa.Float(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_travel_profiles_user_id", "travel_profiles", ["user_id"])

    op.create_table(
        "mobility_scores",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("score", sa.Float(), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=True),
        sa.Column("trend", sa.String(length=20), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_mobility_scores_user_id", "mobility_scores", ["user_id"])

    op.create_table(
        "feature_vectors",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("vector", sa.JSON(), nullable=False),
        sa.Column("dataset_hash", sa.String(length=128), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=True),
    )

    op.create_table(
        "model_metadata",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("model_name", sa.String(length=120), nullable=False),
        sa.Column("version", sa.String(length=64), nullable=False),
        sa.Column("accuracy", sa.Float(), nullable=True),
        sa.Column("hyperparameters", sa.JSON(), nullable=True),
        sa.Column("dataset_snapshot_hash", sa.String(length=128), nullable=True),
        sa.Column("artifact_path", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=True),
    )
    op.create_index("ix_model_name_version", "model_metadata", ["model_name", "version"], unique=True)

    op.create_table(
        "migration_graphs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("snapshot_date", sa.DateTime(), nullable=True),
        sa.Column("graph_payload", sa.JSON(), nullable=True),
        sa.Column("community_payload", sa.JSON(), nullable=True),
    )

    op.create_table(
        "api_request_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("request_id", sa.String(length=100), nullable=False),
        sa.Column("method", sa.String(length=10), nullable=False),
        sa.Column("path", sa.String(length=255), nullable=False),
        sa.Column("status_code", sa.Integer(), nullable=False),
        sa.Column("duration_ms", sa.Float(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_api_path_created", "api_request_logs", ["path", "created_at"])


def downgrade() -> None:
    op.drop_table("api_request_logs")
    op.drop_table("migration_graphs")
    op.drop_table("model_metadata")
    op.drop_table("feature_vectors")
    op.drop_table("mobility_scores")
    op.drop_table("travel_profiles")
    op.drop_table("users")
