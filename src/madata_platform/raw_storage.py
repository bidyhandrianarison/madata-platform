import json
import re
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4


def save_snapshot(
    observations: list[dict[str, object]],
    *,
    raw_responses: list[bytes],
    request_parameters: list[dict[str, int | str]],
    data_dir: Path,
    country_code: str,
    indicator_code: str,
) -> Path:
    """Enregistre un snapshot JSON et son manifeste dans un nouveau dossier."""
    for value in (country_code, indicator_code):
        if value in {".", ".."} or not re.fullmatch(r"[A-Za-z0-9._-]+", value):
            raise ValueError(f"Identifiant invalide : {value!r}")
    if not raw_responses or len(raw_responses) != len(request_parameters):
        raise ValueError(
            "Chaque réponse brute doit avoir ses paramètres de requête."
        )

    ingested_at = datetime.now(UTC)
    run_id = f"{ingested_at:%Y%m%dT%H%M%S.%fZ}-{uuid4().hex[:8]}"
    parent = data_dir / "raw" / "worldbank" / country_code / indicator_code
    parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(dir=parent) as temporary_dir:
        staging = Path(temporary_dir)
        responses_dir = staging / "responses"
        responses_dir.mkdir()
        response_files = []
        for page, raw_response in enumerate(raw_responses, start=1):
            filename = f"page-{page:03}.json"
            (responses_dir / filename).write_bytes(raw_response)
            response_files.append(f"responses/{filename}")

        manifest = {
            "source": "worldbank",
            "country": country_code,
            "indicator": indicator_code,
            "parameters": request_parameters,
            "run_id": run_id,
            "ingested_at": ingested_at.isoformat(),
            "status": "success",
            "row_count": len(observations),
            "response_files": response_files,
        }
        (staging / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        destination = parent / run_id
        staging.rename(destination)
    return destination
