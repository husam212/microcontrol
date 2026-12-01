#!/usr/bin/env python3

import subprocess
from utils.logger import LogLevel, Logger
from utils.settings import load_settings

def get_brightness(logging: Logger) -> int:
    """Get the current brightness level

    Returns:
        int: current brightness percentage
    """
    try:
        output = subprocess.getoutput("brightnessctl g")
        max_brightness = int(subprocess.getoutput("brightnessctl m"))
        current_brightness = int(output)
        return int((current_brightness / max_brightness) * 100)
    except Exception as e:
        logging.log(LogLevel.Error, f"Failed getting brightness: {e}")
        return 0


def set_brightness(value: int, logging: Logger) -> None:
    """Set the brightness level

    Args:
        value (int): brightness percentage to set
    """
    try:
        subprocess.run(["brightnessctl", "s", f"{value}%"], check=True, stdout=subprocess.DEVNULL)
    except subprocess.CalledProcessError as e:
        logging.log(LogLevel.Error, f"Failed setting brightness: {e}")


def apply_bluelight(logging: Logger) -> None:
    """Apply the saved blue light temperature to every connected display.

    gammastep only adjusts the outputs that are connected when it starts, so
    it must be restarted when a display is plugged in or out (see
    services/display_service.py). At the neutral temperature (6500 K) no
    filter is applied, so gammastep is stopped and not restarted.
    """
    temperature = int(load_settings(logging).get("gamma", 6500))

    # Kill any existing gammastep process
    subprocess.run(
        ["pkill", "-f", "gammastep"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    if temperature == 6500:
        return
    # Start a new gammastep process with the saved temperature
    subprocess.Popen(
        ["gammastep", "-O", str(temperature)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
