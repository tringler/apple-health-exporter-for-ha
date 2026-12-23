"""Config flow for the Apple Health integration."""

from __future__ import annotations

import secrets
from typing import Any

from homeassistant.components import webhook
from homeassistant.config_entries import (
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
    OptionsFlowWithReload,
)
from homeassistant.const import CONF_NAME, CONF_WEBHOOK_ID
from homeassistant.core import callback
from homeassistant.helpers.network import NoURLAvailableError
import probatio

from .const import (
    CONF_ENABLE_HIGH_SENSITIVE_SENSORS,
    CONF_ENABLE_SENSORS_WITH_DATA,
    CONF_SECRET,
    CONF_STALE_AFTER_HOURS,
    DEFAULT_ENABLE_HIGH_SENSITIVE_SENSORS,
    DEFAULT_ENABLE_SENSORS_WITH_DATA,
    DEFAULT_NAME,
    DEFAULT_STALE_AFTER_HOURS,
    DOMAIN,
    MAX_STALE_AFTER_HOURS,
    MIN_STALE_AFTER_HOURS,
)
from .coordinator import AppleHealthConfigEntry
from .credentials_schema import credentials_schema
from .handle_setup_webhook import async_handle_setup_webhook
from .pending_setup_store import clear_pending_setup, get_pending_setup, store_pending_setup
from .prepare_webhook_credentials import prepare_webhook_credentials


class AppleHealthConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle Apple Health config, reconfigure, and reauth flows."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize pending webhook credentials."""
        self._name = DEFAULT_NAME
        self._webhook_id = ""
        self._secret = ""
        self._webhook_url = ""
        self._setup_webhook_registered = False
        self._rotated_entry: AppleHealthConfigEntry | None = None

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for a display name, then create webhook credentials."""
        errors: dict[str, str] = {}
        if user_input is not None:
            self._name = str(user_input[CONF_NAME]).strip() or DEFAULT_NAME
            try:
                self._webhook_id, self._secret, self._webhook_url = prepare_webhook_credentials(
                    self.hass
                )
            except NoURLAvailableError:
                errors["base"] = "cannot_connect"
            else:
                self._register_setup_webhook()
                return await self.async_step_confirm()

        return self.async_show_form(
            step_id="user",
            data_schema=probatio.Schema(
                {probatio.Required(CONF_NAME, default=DEFAULT_NAME): str}
            ),
            errors=errors,
        )

    async def async_step_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Show the webhook credentials and wait until the iPhone ping succeeds."""
        errors: dict[str, str] = {}
        if user_input is not None:
            pending = get_pending_setup(self._webhook_id)
            if pending is None or not pending.ping_ok or not pending.device_id:
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(pending.device_id)
                self._abort_if_unique_id_configured()
                self._clear_setup_webhook()
                return self.async_create_entry(
                    title=self._name,
                    data={
                        CONF_NAME: self._name,
                        CONF_WEBHOOK_ID: self._webhook_id,
                        CONF_SECRET: self._secret,
                    },
                )

        return self.async_show_form(
            step_id="confirm",
            data_schema=credentials_schema(self._webhook_url, self._secret),
            description_placeholders={"webhook_url": self._webhook_url},
            errors=errors,
        )

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Rotate the webhook secret after the iPhone proves the new secret works."""
        return await self._async_rotate_secret("reconfigure", user_input)

    async def async_step_reauth(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Start reauthentication by rotating the webhook secret."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Show a new secret and wait until the iPhone proves it works."""
        return await self._async_rotate_secret("reauth_confirm", user_input)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: AppleHealthConfigEntry) -> OptionsFlow:
        """Return the options flow."""
        return AppleHealthOptionsFlow()

    def async_remove(self) -> None:
        """Drop temporary setup state when the flow ends."""
        self._clear_setup_webhook()
        self._clear_rotated_secret()

    async def _async_rotate_secret(
        self, step_id: str, user_input: dict[str, Any] | None
    ) -> ConfigFlowResult:
        """Generate a new secret and save it only after a successful iPhone ping."""
        entry = (
            self._get_reconfigure_entry()
            if step_id == "reconfigure"
            else self._get_reauth_entry()
        )
        coordinator = getattr(entry, "runtime_data", None)
        self._rotated_entry = entry
        errors: dict[str, str] = {}
        if user_input is not None:
            if coordinator is None or not coordinator.pending_secret_verified:
                errors["base"] = "cannot_connect"
            else:
                coordinator.clear_pending_secret()
                self._rotated_entry = None
                return self.async_update_reload_and_abort(
                    entry,
                    data_updates={CONF_SECRET: self._secret},
                )

        if not self._secret:
            self._webhook_id = entry.data[CONF_WEBHOOK_ID]
            self._secret = secrets.token_hex(16)
            try:
                self._webhook_url = webhook.async_generate_url(self.hass, self._webhook_id)
            except NoURLAvailableError:
                return self.async_abort(reason="cannot_connect")
            if coordinator is not None:
                coordinator.set_pending_secret(self._secret)

        return self.async_show_form(
            step_id=step_id,
            data_schema=credentials_schema(self._webhook_url, self._secret),
            description_placeholders={"webhook_url": self._webhook_url},
            errors=errors,
        )

    def _register_setup_webhook(self) -> None:
        """Listen for the setup ping before the config entry exists."""
        store_pending_setup(self._webhook_id, self._secret)
        webhook.async_register(
            self.hass,
            DOMAIN,
            self._name,
            self._webhook_id,
            async_handle_setup_webhook,
            allowed_methods=["POST", "PUT"],
        )
        self._setup_webhook_registered = True

    def _clear_setup_webhook(self) -> None:
        """Unregister the temporary setup webhook and forget its ping state."""
        if not self._setup_webhook_registered or not self._webhook_id:
            return
        webhook.async_unregister(self.hass, self._webhook_id)
        clear_pending_setup(self._webhook_id)
        self._setup_webhook_registered = False

    def _clear_rotated_secret(self) -> None:
        """Forget a rotated secret when reconfigure or reauth ends without saving."""
        if self._rotated_entry is None:
            return
        coordinator = getattr(self._rotated_entry, "runtime_data", None)
        if coordinator is not None:
            coordinator.clear_pending_secret()
        self._rotated_entry = None


class AppleHealthOptionsFlow(OptionsFlowWithReload):
    """Configure the stale-sync timeout and sensor enablement."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the stale timeout and the sensor enablement switches."""
        if user_input is not None:
            return self.async_create_entry(data=user_input)

        current_hours = self.config_entry.options.get(
            CONF_STALE_AFTER_HOURS, DEFAULT_STALE_AFTER_HOURS
        )
        current_enable = self.config_entry.options.get(
            CONF_ENABLE_SENSORS_WITH_DATA, DEFAULT_ENABLE_SENSORS_WITH_DATA
        )
        current_high_sensitive = self.config_entry.options.get(
            CONF_ENABLE_HIGH_SENSITIVE_SENSORS,
            DEFAULT_ENABLE_HIGH_SENSITIVE_SENSORS,
        )
        return self.async_show_form(
            step_id="init",
            data_schema=probatio.Schema(
                {
                    probatio.Required(
                        CONF_STALE_AFTER_HOURS, default=current_hours
                    ): probatio.All(
                        probatio.Coerce(int),
                        probatio.Range(min=MIN_STALE_AFTER_HOURS, max=MAX_STALE_AFTER_HOURS),
                    ),
                    probatio.Required(
                        CONF_ENABLE_SENSORS_WITH_DATA, default=current_enable
                    ): bool,
                    probatio.Required(
                        CONF_ENABLE_HIGH_SENSITIVE_SENSORS,
                        default=current_high_sensitive,
                    ): bool,
                }
            ),
        )
