"""create auth sessions"""
from alembic import op
import sqlalchemy as sa

revision = "0015_auth_sessions"
down_revision = "0014_rbac"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table("auth_sessions", sa.Column("id", sa.Uuid(), nullable=False), sa.Column("user_id", sa.Uuid(), nullable=False), sa.Column("refresh_token_hash", sa.String(64), nullable=False), sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False), sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()), sa.ForeignKeyConstraint(["user_id"], ["users.id"]), sa.PrimaryKeyConstraint("id"), sa.UniqueConstraint("refresh_token_hash"))
    op.create_index("ix_auth_sessions_user_id", "auth_sessions", ["user_id"], unique=False)
    op.create_index("ix_auth_sessions_refresh_token_hash", "auth_sessions", ["refresh_token_hash"], unique=False)


def downgrade() -> None:
    op.drop_table("auth_sessions")
