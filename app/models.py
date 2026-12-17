"""SQLAlchemy models: the table definitions Alembic compares against to generate migrations.

The API queries with psycopg so RLS applies per user (see app.core.db); these models describe the
schema only. Things a model cannot express (RLS policies, grants, functions, triggers) go into the
migration by hand with op.execute().

Add a table: declare a model below, run `alembic revision --autogenerate -m "..."`, then add row
level security, grants and policies to the new revision by hand.
"""

from sqlalchemy import Column, Table
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


# Supabase's sign-in accounts. Declared only so foreign keys resolve; Alembic never manages it.
auth_users = Table(
    "users", Base.metadata, Column("id", UUID(as_uuid=True), primary_key=True), schema="auth"
)
