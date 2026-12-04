from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from alembic.config import Config
from alembic.script import ScriptDirectory
from pydantic import ValidationError
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncEngine

pytestmark = pytest.mark.database

API_ROOT = Path(__file__).resolve().parents[1]

START_DATABASE_HINT = (
    "Cannot reach PostgreSQL with DATABASE_URL. Start it with "
    "`docker compose up -d --wait postgres` and apply the migrations with "
    "`uv run alembic upgrade head`. To run only the tests that need no database, "
    'use `uv run pytest -m "not database"`.'
)


@pytest.fixture
async def engine() -> AsyncIterator[AsyncEngine]:
    # core.database reads DATABASE_URL when it is imported. Importing it here, and not at
    # the top of the file, keeps `pytest -m "not database"` working without a .env file.
    try:
        from core.database import engine
    except ValidationError:
        pytest.fail(
            "DATABASE_URL is not set. Copy .env.example to .env at the repository root."
        )

    yield engine
    # The engine is a module-level object and each test has its own event loop,
    # so the pooled connections are closed after every test.
    await engine.dispose()


async def test_database_answers(engine: AsyncEngine) -> None:
    try:
        async with engine.connect() as connection:
            result = await connection.execute(text("SELECT 1"))
    except (OSError, SQLAlchemyError) as error:
        pytest.fail(f"{START_DATABASE_HINT} ({type(error).__name__})")

    assert result.scalar_one() == 1


async def test_migrations_were_applied_up_to_head(engine: AsyncEngine) -> None:
    config = Config(str(API_ROOT / "alembic.ini"))
    heads = ScriptDirectory.from_config(config).get_heads()

    try:
        async with engine.connect() as connection:
            result = await connection.execute(
                text("SELECT version_num FROM alembic_version")
            )
            versions = list(result.scalars())
    except (OSError, SQLAlchemyError) as error:
        pytest.fail(f"{START_DATABASE_HINT} ({type(error).__name__})")

    assert versions == heads
