"""Config-flow schema for Apple Health webhook credentials."""

from __future__ import annotations

from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)
import probatio


def credentials_schema(webhook_url: str, secret: str) -> probatio.Schema:
    """Show the complete webhook URL and a hidden secret for copying."""
    return probatio.Schema(
        {
            probatio.Required("webhook_url", default=webhook_url): TextSelector(
                TextSelectorConfig(type=TextSelectorType.URL)
            ),
            probatio.Required("secret", default=secret): TextSelector(
                TextSelectorConfig(type=TextSelectorType.PASSWORD)
            ),
        }
    )
