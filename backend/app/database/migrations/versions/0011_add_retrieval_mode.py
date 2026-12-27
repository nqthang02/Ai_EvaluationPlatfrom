"""add retrieval_mode to model_configurations and allow benchmarks to vary it

Cấu hình đã có đều chạy bằng truy xuất vector, nên giá trị mặc định của cột là đúng với lịch sử.

Revision ID: 0011
Revises: 0010
Create Date: 2026-12-27
"""
import sqlalchemy as sa
from alembic import op

revision = "0011"
down_revision = "0010"
branch_labels = None
depends_on = None

VARIED = "ck_benchmark_runs_varied_variable"


def upgrade() -> None:
    op.add_column("model_configurations", sa.Column("retrieval_mode", sa.String(length=20), server_default="vector", nullable=False))
    op.create_check_constraint("ck_model_configurations_retrieval_mode", "model_configurations", "retrieval_mode IN ('vector', 'hybrid')")
    op.drop_constraint(VARIED, "benchmark_runs", type_="check")
    op.create_check_constraint(
        VARIED, "benchmark_runs", "varied_variable IN ('llm_model', 'top_k', 'prompt_version', 'retrieval_mode')"
    )


def downgrade() -> None:
    op.drop_constraint(VARIED, "benchmark_runs", type_="check")
    # NOT VALID: giữ lại các benchmark đã so sánh cách truy xuất, chỉ chặn bản ghi mới.
    op.execute(
        f"ALTER TABLE benchmark_runs ADD CONSTRAINT {VARIED} "
        "CHECK (varied_variable IN ('llm_model', 'top_k', 'prompt_version')) NOT VALID"
    )
    op.drop_constraint("ck_model_configurations_retrieval_mode", "model_configurations", type_="check")
    op.drop_column("model_configurations", "retrieval_mode")
