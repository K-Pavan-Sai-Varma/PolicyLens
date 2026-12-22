"""Root FastAPI export for the standalone Vercel release."""

import os
import tempfile
from pathlib import Path

# No cache writes to the read-only deployment or runtime model downloads.
scratch = Path(tempfile.gettempdir())
os.environ.update(
    HF_HOME=str(scratch / "hf"),
    XDG_CACHE_HOME=str(scratch / "xdg"),
    HF_HUB_OFFLINE="1",
    ANONYMIZED_TELEMETRY="False",
    TOKENIZERS_PARALLELISM="false",
    PYTHONDONTWRITEBYTECODE="1",
)
from scripts import prepare_encoder  # noqa: E402

prepare_encoder.FOLDER = prepare_encoder.ROOT / "encoder"
from app.api.serverless import build  # noqa: E402

app = build()
