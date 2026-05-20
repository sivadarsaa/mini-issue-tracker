from tortoise import Tortoise, connections

from app.config import get_settings

def get_tortoise_config() -> dict[str, object]:
    settings = get_settings()
    return {
        "connections": {"default": str(settings.database_url)},
        "apps": {
            "models": {
                "models": [
                    "app.models.user",
                    "app.models.project",
                    "app.models.issue",
                    "app.models.activity",
                    "aerich.models",
                ],
                "default_connection": "default",
            }
        },
        "use_tz": True,
        "timezone": "UTC",
    }


TORTOISE_ORM = get_tortoise_config()


async def init_db() -> None:
    settings = get_settings()
    await Tortoise.init(config=get_tortoise_config())
    # Force a real round-trip so startup fails fast on bad DB configuration.
    await connections.get("default").execute_query("SELECT 1")
    if settings.testing:
        await Tortoise.generate_schemas(safe=True)


async def close_db() -> None:
    await Tortoise.close_connections()
