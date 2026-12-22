"""One approved loopback demonstration. Expires at UTC midnight, even on restart."""
from functools import partial

from app.api.main import Settings, create_app
from app.api.quota import DEMO_DAY, api_generator
from app.baseline.generation import today


if __name__ == "__main__":
    import uvicorn

    settings = Settings()
    if today() != DEMO_DAY or not settings.enabled():
        raise SystemExit("Demo expired or missing explicit live configuration")
    uvicorn.run(create_app(settings=settings, generator_factory=partial(api_generator, demo=True)),
                host="127.0.0.1", port=8000, access_log=False, proxy_headers=False)
