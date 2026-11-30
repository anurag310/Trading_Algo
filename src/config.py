from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parents[1]
with (ROOT / "config.yaml").open(encoding="utf-8") as f:
    CONFIG = yaml.safe_load(f)
