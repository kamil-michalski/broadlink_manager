"""Stable entity and device identifiers used by existing installations."""

from .const import DOMAIN


def slugify(text: str) -> str:
    """Keep the original BroadLink Manager slug format."""
    return text.lower().replace(" ", "_").replace("-", "_")


def device_identifier(mac_plain: str, device_name: str) -> str:
    """Return the existing device registry identifier."""
    return f"{mac_plain}_{slugify(device_name)}"


def command_unique_id(mac_plain: str, device_name: str, command: str) -> str:
    """Return the existing button unique ID without changing its format."""
    return f"{DOMAIN}_{device_identifier(mac_plain, device_name)}_{slugify(command)}"
