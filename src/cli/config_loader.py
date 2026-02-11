"""
Configuration file loader.

Loads YAML configuration files and merges them with CLI arguments,
giving CLI arguments precedence over file-based defaults.
"""

import logging
from pathlib import Path
from typing import Any, Dict, Optional

import yaml

logger = logging.getLogger(__name__)

DEFAULT_CONFIG_PATH = Path(__file__).parent.parent.parent / "config" / "default.yaml"


def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """Load configuration from a YAML file.

    Args:
        config_path: Path to a YAML config file. If None, uses the default config.

    Returns:
        A dictionary of configuration values.

    Raises:
        FileNotFoundError: If the specified config file does not exist.
    """
    path = Path(config_path) if config_path else DEFAULT_CONFIG_PATH

    if not path.exists():
        if config_path:
            raise FileNotFoundError(f"Config file not found: {config_path}")
        logger.debug("No default config file found, using built-in defaults.")
        return {}

    logger.info("Loading config from %s", path)
    with open(path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f) or {}

    return config


def merge_cli_args(config: Dict[str, Any], args) -> Dict[str, Any]:
    """Merge CLI arguments into a config dictionary.

    CLI arguments take precedence over config file values. Only non-None
    CLI values override config values.

    Args:
        config: Base configuration dictionary from YAML.
        args: Parsed argparse namespace.

    Returns:
        Merged configuration dictionary.
    """
    merged = dict(config)
    args_dict = vars(args)

    # Direct mappings from CLI arg names to config keys
    cli_to_config = {
        "browser": "browser",
        "timeout": "timeout",
    }

    for cli_key, config_key in cli_to_config.items():
        if cli_key in args_dict and args_dict[cli_key] is not None:
            merged[config_key] = args_dict[cli_key]

    return merged
