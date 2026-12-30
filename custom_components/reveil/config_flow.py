"""Installation en un appui : tous les réglages se font sur la carte."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .const import CONF_PERSONS, DOMAIN, NAME
from .manager import is_real_person


class WakeConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is None:
            return self.async_show_form(step_id="user", data_schema=vol.Schema({}))
        persons = [p for p in self.hass.states.async_entity_ids("person") if is_real_person(self.hass, p)]
        return self.async_create_entry(title=NAME, data={}, options={CONF_PERSONS: persons})
