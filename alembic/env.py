# import asyncio
# from logging.config import fileConfig

# from sqlalchemy import engine_from_config
# from sqlalchemy import pool
# from sqlalchemy.engine import Connection
# from sqlalchemy.ext.asyncio import async_engine_from_config

# from alembic import context


# # Load Base and DB config
# from app.models.base import Base  # this is your declarative base
# from app.core.config import settings

# # this is the Alembic Config object, which provides
# # access to the values within the .ini file in use.
# config = context.config

# # Interpret the config file for Python logging.
# # This line sets up loggers basically.
# if config.config_file_name is not None:
#     fileConfig(config.config_file_name)

# # Update SQLAlchemy DB URI dynamically
# config.set_main_option("sqlalchemy.url", settings.SQLALCHEMY_DATABASE_URI)

# # add your model's MetaData object here
# # for 'autogenerate' support
# # from myapp import mymodel
# # target_metadata = mymodel.Base.metadata
# target_metadata = None

# # other values from the config, defined by the needs of env.py,
# # can be acquired:
# # my_important_option = config.get_main_option("my_important_option")
# # ... etc.


# def run_migrations_offline() -> None:
#     """Run migrations in 'offline' mode.

#     This configures the context with just a URL
#     and not an Engine, though an Engine is acceptable
#     here as well.  By skipping the Engine creation
#     we don't even need a DBAPI to be available.

#     Calls to context.execute() here emit the given string to the
#     script output.

#     """
#     url = config.get_main_option("sqlalchemy.url")
#     context.configure(
#         url=url,
#         target_metadata=target_metadata,
#         literal_binds=True,
#         dialect_opts={"paramstyle": "named"},
#     )

#     with context.begin_transaction():
#         context.run_migrations()


# def run_migrations_online() -> None:
#     """Run migrations in 'online' mode.

#     In this scenario we need to create an Engine
#     and associate a connection with the context.

#     """
#     connectable = engine_from_config(
#         config.get_section(config.config_ini_section, {}),
#         prefix="sqlalchemy.",
#         poolclass=pool.NullPool,
#     )

#     with connectable.connect() as connection:
#         context.configure(
#             connection=connection, target_metadata=target_metadata
#         )

#         with context.begin_transaction():
#             context.run_migrations()


# if context.is_offline_mode():
#     run_migrations_offline()
# else:
#     run_migrations_online()

from app.models.user import User
from app.models.role import Role
from app.models.permission import Permission
from app.models.role_permission import RolePermission
from app.models import user, role, role_permission, permission
from app.models import mood, journal
from app.models import content
from app.models import habit, event

from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context

from app.models.base import Base
from app.core.config import settings

# this is the Alembic Config object
config = context.config

# configure loggers
fileConfig(config.config_file_name)

# set metadata for 'autogenerate' support
target_metadata = Base.metadata

def run_migrations_online():
    connectable = engine_from_config(
        {
            "sqlalchemy.url": settings.SQLALCHEMY_DATABASE_URI
        },
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            render_as_batch=True,
        )

        with context.begin_transaction():
            context.run_migrations()

        # Seeding after migrations
        try:
            from sqlalchemy.orm import Session
            from app.utils.seed_rbac import seed_rbac
            from app.utils.seed_users import seed_users

            db = Session(bind=connection)
            seed_rbac(db)
            print("RBAC seed complete.")

            seed_users(db)
            print("User seed complete.")

        except Exception as e:
            print(f"Seeding failed: {e}")

if context.is_offline_mode():
    raise Exception("Offline mode not supported")
else:
    run_migrations_online()
