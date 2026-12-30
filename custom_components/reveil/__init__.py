"""Réveil : allume les lumières choisies quand le réveil d'un iPhone sonne."""

from __future__ import annotations

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.storage import Store
from homeassistant.helpers.typing import ConfigType

from .const import DOMAIN, PLATFORMS
from .frontend import async_remove_card, async_setup_card
from .manager import WakeManager

type WakeConfigEntry = ConfigEntry[WakeManager]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Déclare les actions."""

    def manager() -> WakeManager:
        entries = hass.config_entries.async_loaded_entries(DOMAIN)
        if not entries:
            raise ServiceValidationError("L'intégration Réveil n'est pas chargée")
        return entries[0].runtime_data

    async def wake(call: ServiceCall) -> None:
        await manager().async_wake(call.data["person"])

    async def test(call: ServiceCall) -> None:
        await manager().async_test()

    hass.services.async_register(DOMAIN, "wake", wake, vol.Schema({vol.Required("person"): cv.entity_id}))
    hass.services.async_register(DOMAIN, "test", test, vol.Schema({}))
    return True


async def async_setup_entry(hass: HomeAssistant, entry: WakeConfigEntry) -> bool:
    manager = WakeManager(hass, entry)
    await manager.async_load()
    entry.runtime_data = manager
    await async_setup_card(hass)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    manager.async_start()
    entry.async_on_unload(manager.async_stop)
    entry.async_on_unload(entry.add_update_listener(_async_reload))
    return True


async def _async_reload(hass: HomeAssistant, entry: WakeConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: WakeConfigEntry) -> bool:
    if unloaded := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        await entry.runtime_data.store.async_save(entry.runtime_data.data())
    return unloaded


async def async_remove_entry(hass: HomeAssistant, entry: WakeConfigEntry) -> None:
    await Store(hass, 1, f"{DOMAIN}.{entry.entry_id}").async_remove()
    await async_remove_card(hass)
