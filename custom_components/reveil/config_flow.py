"""Installation et options."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import selector as sel

from .const import (
    CONF_DAYLIGHT, CONF_END, CONF_LIGHTS, CONF_PERSONS, CONF_PRESENCE, CONF_START, DEFAULTS, DOMAIN,
)


def _schema(current: dict[str, Any]) -> vol.Schema:
    values = {**DEFAULTS, **current}
    return vol.Schema({
        vol.Required(CONF_LIGHTS, default=values[CONF_LIGHTS]): sel.EntitySelector(
            sel.EntitySelectorConfig(domain=["light", "switch"], multiple=True)
        ),
        vol.Required(CONF_PERSONS, default=values[CONF_PERSONS]): sel.EntitySelector(
            sel.EntitySelectorConfig(domain="person", multiple=True)
        ),
        vol.Required(CONF_START, default=values[CONF_START]): sel.TimeSelector(),
        vol.Required(CONF_END, default=values[CONF_END]): sel.TimeSelector(),
        vol.Required(CONF_DAYLIGHT, default=values[CONF_DAYLIGHT]): sel.BooleanSelector(),
        vol.Required(CONF_PRESENCE, default=values[CONF_PRESENCE]): sel.BooleanSelector(),
    })


def _errors(options: dict[str, Any]) -> dict[str, str]:
    errors = {key: f"no_{key}" for key in (CONF_LIGHTS, CONF_PERSONS) if not options.get(key)}
    if options[CONF_START] == options[CONF_END]:
        errors[CONF_END] = "same_time"
    return errors


class WakeConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        current, errors = {CONF_PERSONS: self.hass.states.async_entity_ids("person")}, {}
        if not current[CONF_PERSONS]:
            return self.async_abort(reason="no_person")
        if user_input is not None:
            current, errors = user_input, _errors(user_input)
            if not errors:
                return self.async_create_entry(title="Réveil", data={}, options=current)
        return self.async_show_form(step_id="user", data_schema=_schema(current), errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return WakeOptionsFlow()


class WakeOptionsFlow(OptionsFlow):
    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        current, errors = dict(self.config_entry.options), {}
        if user_input is not None:
            current, errors = user_input, _errors(user_input)
            if not errors:
                return self.async_create_entry(data=current)
        return self.async_show_form(step_id="init", data_schema=_schema(current), errors=errors)
