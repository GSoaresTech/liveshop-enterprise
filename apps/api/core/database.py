from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from core.settings import get_settings

engine = create_async_engine(get_settings().database_url)

# expire_on_commit=False: no modo assíncrono, ler um atributo expirado depois do
# commit tenta ir ao banco fora do contexto assíncrono e gera MissingGreenlet.
# Todo relacionamento lido depois da consulta é carregado nela com selectinload
# ou joinedload.
async_session_factory = async_sessionmaker(engine, expire_on_commit=False)


async def get_session() -> AsyncIterator[AsyncSession]:
    """Dependência do FastAPI: uma AsyncSession por requisição."""
    async with async_session_factory() as session:
        yield session
