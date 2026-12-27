"""Config flow for PVOutput Uploader integration."""
from __future__ import annotations

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import section
from homeassistant.helpers import selector

from .const import (
    CONF_API_KEY,
    CONF_ENERGY_ENTITY,
    CONF_END_TIME,
    CONF_NAME,
    CONF_POWER_ENTITY,
    CONF_START_TIME,
    CONF_SUN_OFFSET,
    CONF_SYSTEM_ID,
    CONF_TEMPERATURE_ENTITY,
    CONF_UPLOAD_INTERVAL,
    CONF_WINDOW_MODE,
    DEFAULT_END_TIME,
    DEFAULT_START_TIME,
    DEFAULT_SUN_OFFSET,
    DEFAULT_UPLOAD_INTERVAL,
    DEFAULT_WINDOW_MODE,
    DOMAIN,
)

SECTION_CONNECTION = "connection"
SECTION_WINDOW_FIXED = "window_fixed"
SECTION_WINDOW_SUN = "window_sun"


def _flatten_sections(user_input: dict) -> dict:
    """Move the values of all sections to the top level."""
    data = dict(user_input)
    for key in (SECTION_CONNECTION, SECTION_WINDOW_FIXED, SECTION_WINDOW_SUN):
        data.update(data.pop(key, {}))
    return data


class PVOutputUploaderConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for PVOutput Uploader."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Handle the initial step."""
        errors = {}

        if user_input is not None:
            user_input = _flatten_sections(user_input)
            unique_id = f"{user_input[CONF_SYSTEM_ID]}"
            await self.async_set_unique_id(unique_id)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=user_input[CONF_NAME],
                data=user_input,
            )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({
                vol.Required(CONF_NAME): str,
                vol.Required(SECTION_CONNECTION): section(
                    vol.Schema({
                        vol.Required(CONF_API_KEY): str,
                        vol.Required(CONF_SYSTEM_ID): str,
                    }),
                    {"collapsed": False},
                ),
                vol.Required(CONF_POWER_ENTITY): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain=["sensor"])
                ),
                vol.Required(CONF_ENERGY_ENTITY): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain=["sensor"])
                ),
                vol.Optional(CONF_TEMPERATURE_ENTITY): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain=["sensor"])
                ),
                vol.Optional(CONF_UPLOAD_INTERVAL, default=DEFAULT_UPLOAD_INTERVAL): selector.NumberSelector(
                    selector.NumberSelectorConfig(min=5, max=60, step=5, mode="box")
                ),
                vol.Optional(CONF_WINDOW_MODE, default=DEFAULT_WINDOW_MODE): selector.SelectSelector(
                    selector.SelectSelectorConfig(options=["fixed", "sun"], translation_key="window_mode")
                ),
                vol.Required(SECTION_WINDOW_FIXED): section(
                    vol.Schema({
                        vol.Optional(CONF_START_TIME, default=DEFAULT_START_TIME): str,
                        vol.Optional(CONF_END_TIME, default=DEFAULT_END_TIME): str,
                    }),
                    {"collapsed": False},
                ),
                vol.Required(SECTION_WINDOW_SUN): section(
                    vol.Schema({
                        vol.Optional(CONF_SUN_OFFSET, default=DEFAULT_SUN_OFFSET): selector.NumberSelector(
                            selector.NumberSelectorConfig(min=0, max=180, step=5, mode="box")
                        ),
                    }),
                    {"collapsed": False},
                ),
            }),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return PVOutputUploaderOptionsFlow()


class PVOutputUploaderOptionsFlow(config_entries.OptionsFlow):
    """Handle options for PVOutput Uploader."""

    async def async_step_init(self, user_input=None):
        """Handle options step."""
        if user_input is not None:
            return self.async_create_entry(title="", data=_flatten_sections(user_input))

        current = {**self.config_entry.data, **self.config_entry.options}

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({
                vol.Required(SECTION_CONNECTION): section(
                    vol.Schema({
                        vol.Required(CONF_API_KEY, default=current.get(CONF_API_KEY, "")): str,
                        vol.Required(CONF_SYSTEM_ID, default=current.get(CONF_SYSTEM_ID, "")): str,
                    }),
                    {"collapsed": False},
                ),
                vol.Required(CONF_POWER_ENTITY, default=current.get(CONF_POWER_ENTITY, "")): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain=["sensor"])
                ),
                vol.Required(CONF_ENERGY_ENTITY, default=current.get(CONF_ENERGY_ENTITY, "")): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain=["sensor"])
                ),
                vol.Optional(
                    CONF_TEMPERATURE_ENTITY,
                    description={"suggested_value": current.get(CONF_TEMPERATURE_ENTITY)},
                ): selector.EntitySelector(
                    selector.EntitySelectorConfig(domain=["sensor"])
                ),
                vol.Optional(CONF_UPLOAD_INTERVAL, default=current.get(CONF_UPLOAD_INTERVAL, DEFAULT_UPLOAD_INTERVAL)): selector.NumberSelector(
                    selector.NumberSelectorConfig(min=5, max=60, step=5, mode="box")
                ),
                vol.Optional(CONF_WINDOW_MODE, default=current.get(CONF_WINDOW_MODE, DEFAULT_WINDOW_MODE)): selector.SelectSelector(
                    selector.SelectSelectorConfig(options=["fixed", "sun"], translation_key="window_mode")
                ),
                vol.Required(SECTION_WINDOW_FIXED): section(
                    vol.Schema({
                        vol.Optional(CONF_START_TIME, default=current.get(CONF_START_TIME, DEFAULT_START_TIME)): str,
                        vol.Optional(CONF_END_TIME, default=current.get(CONF_END_TIME, DEFAULT_END_TIME)): str,
                    }),
                    {"collapsed": False},
                ),
                vol.Required(SECTION_WINDOW_SUN): section(
                    vol.Schema({
                        vol.Optional(CONF_SUN_OFFSET, default=current.get(CONF_SUN_OFFSET, DEFAULT_SUN_OFFSET)): selector.NumberSelector(
                            selector.NumberSelectorConfig(min=0, max=180, step=5, mode="box")
                        ),
                    }),
                    {"collapsed": False},
                ),
            }),
        )