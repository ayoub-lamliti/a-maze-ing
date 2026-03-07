"""Configuration file parser for the maze generator.

Reads a plain-text KEY=VALUE config file, validates all required fields,
and returns a typed dictionary ready for use by MazeGenerator.
"""

from typing import Dict, Any
from mazegen.error import ConfigError
import sys
import os
import time


def parse_config(file_path: str) -> Dict[str, Any]:
    """Parse the maze configuration file and return validated settings.

    Lines starting with '#' and blank lines are ignored. Each valid line
    must follow the format 'KEY=VALUE'. Mandatory keys are checked after
    parsing; missing or invalid values raise ConfigError and exit.

    Required keys:
        WIDTH, HEIGHT: Positive integers for maze dimensions.
        ENTRY, EXIT: Coordinates as 'x,y' within maze bounds.
        OUTPUT_FILE: Path for the hex output file.
        PERFECT: 'true' or 'false'.

    Optional keys:
        SEED: Integer RNG seed for reproducibility (default: None).

    Args:
        file_path: Path to the configuration file.

    Returns:
        Dictionary with typed, validated configuration values.

    Raises:
        SystemExit: On file not found, permission error, or invalid config.
    """
    config: dict[str, Any] = {}

    # keys that must be present in the config file
    keys: set[str] = {
        "WIDTH",
        "HEIGHT",
        "ENTRY",
        "EXIT",
        "OUTPUT_FILE",
        "PERFECT",
    }

    try:
        with open(file_path, "r") as f:
            for line in f:
                # strip inline comments and whitespace
                line = line.split("#")[0].strip()

                # skip blank lines and lines without an '=' sign
                if not line or "=" not in line:
                    continue

                # split on the first '=' only to allow '=' in values
                key, value = line.split("=", 1)
                config[key.strip()] = value.strip()

        # check that all required keys are present
        missing = keys.difference(config.keys())
        if missing:
            raise ConfigError(0, f"Missing keys: {', '.join(missing)}")

        # cast and validate each field
        config["WIDTH"] = int(config["WIDTH"])
        config["HEIGHT"] = int(config["HEIGHT"])

        if config["PERFECT"].lower() not in ["true", "false"]:
            raise ConfigError(0, "PERFECT must be 'true' or 'false'.")
        config["PERFECT"] = config["PERFECT"].lower() == "true"

        # parse coordinates from 'x,y' strings
        config["ENTRY"] = tuple(map(int, config["ENTRY"].split(",")))
        config["EXIT"] = tuple(map(int, config["EXIT"].split(",")))

        if config["WIDTH"] <= 0 or config["HEIGHT"] <= 0:
            raise ConfigError(0, "WIDTH and HEIGHT must be positive integers.")

        # verify entry and exit are within the maze bounds
        in_bounds = (
            0 <= config["ENTRY"][0] < config["WIDTH"]
            and 0 <= config["ENTRY"][1] < config["HEIGHT"]
        )
        in_bounds &= (
            0 <= config["EXIT"][0] < config["WIDTH"]
            and 0 <= config["EXIT"][1] < config["HEIGHT"]
        )
        if not in_bounds:
            raise ConfigError(
                0,
                "ENTRY and EXIT coordinates must be within maze bounds.",
            )

        if config["ENTRY"] == config["EXIT"]:
            raise ConfigError(
                0, "ENTRY and EXIT must be different coordinates."
            )

        # if the output file already exists, append a unique suffix to avoid
        # overwriting an existing file
        if os.path.isfile(config["OUTPUT_FILE"]):
            name, ext = os.path.splitext(config["OUTPUT_FILE"])
            config["OUTPUT_FILE"] = f"{name}_{int(time.time())}{ext}"

        # optional seed — None means a different maze every run
        config["SEED"] = int(config["SEED"]) if "SEED" in config else None

        return config

    except FileNotFoundError:
        print(f"❌ Error: The file '{file_path}' was not found.")
        sys.exit(1)
    except PermissionError as e:
        print(f"❌ Permission error: {e}")
        sys.exit(1)
    except ConfigError as e:
        print(e)
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error parsing configuration: {e}")
        sys.exit(1)
