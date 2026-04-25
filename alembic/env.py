import os
from logging.config import fileConfig

from dotenv import load_dotenv
from sqlalchemy import engine_from_config, pool

from alembic import context

# Carregar variaveis de ambiente
load_dotenv()

config = context.config

# Configurar a URL do banco a partir da variavel de ambiente
database_url = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5436/infinityCreatorsDatabase",
)
config.set_main_option("sqlalchemy.url", database_url)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# =============================================
# IMPORTAR TODOS OS MODELS AQUI
# Cada vez que criar uma nova entity, adicione
# o import aqui para o Alembic detectar
# =============================================
from app.modules.shared.infra.database.orm.metadata import Base  # noqa: E402, F401
from app.modules.identity.domain.entities import user  # noqa: E402, F401
from app.modules.youtube.domain.entities import youtube_content  # noqa: E402, F401
from app.modules.brand.domain.entities import brand  # noqa: E402, F401
from app.modules.content.domain.entities import content_request  # noqa: E402, F401

target_metadata = [Base.metadata]


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
