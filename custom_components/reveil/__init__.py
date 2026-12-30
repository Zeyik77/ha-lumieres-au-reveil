"""Lumières au réveil : allume les lumières choisies quand le réveil d'un iPhone sonne."""

from __future__ import annotations

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv, entity_registry as er
from homeassistant.helpers.storage import Store
from homeassistant.helpers.typing import ConfigType

from .const import (
    CONF_DAYLIGHT, CONF_END, CONF_LEVELS, CONF_LIGHTS, CONF_PERSONS, CONF_PRESENCE, CONF_START, DOMAIN, NAME,
    PLATFORMS,
)
from .frontend import async_remove_card, async_setup_card
from .manager import WakeManager

type WakeConfigEntry = ConfigEntry[WakeManager]

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Déclare les actions."""

    def manager() -> WakeManager:
        entries = hass.config_entries.async_loaded_entries(DOMAIN)
        if not entries:
            raise ServiceValidationError("L'intégration Lumières au réveil n'est pas chargée")
        return entries[0].runtime_data

    async def wake(call: ServiceCall) -> None:
        await manager().async_wake(call.data["person"])

    async def configure(call: ServiceCall) -> None:
        manager().configure(dict(call.data))

    async def test(call: ServiceCall) -> None:
        await manager().async_test()

    hass.services.async_register(DOMAIN, "wake", wake, vol.Schema({vol.Required("person"): cv.entity_id}))
    hass.services.async_register(DOMAIN, "configure", configure, vol.Schema({
        vol.Optional(CONF_LIGHTS): cv.entities_domain(["light", "switch"]),
        vol.Optional(CONF_LEVELS): {cv.entity_id: vol.All(vol.Coerce(int), vol.Range(min=1, max=100))},
        vol.Optional(CONF_PERSONS): cv.entities_domain("person"),
        vol.Optional(CONF_START): cv.time,
        vol.Optional(CONF_END): cv.time,
        vol.Optional(CONF_DAYLIGHT): cv.boolean,
        vol.Optional(CONF_PRESENCE): cv.boolean,
    }))
    hass.services.async_register(DOMAIN, "test", test, vol.Schema({}))
    return True


async def async_setup_entry(hass: HomeAssistant, entry: WakeConfigEntry) -> bool:
    manager = WakeManager(hass, entry)
    await manager.async_load()
    entry.runtime_data = manager
    if entry.title == "Réveil":  # nom des versions 1.0 à 1.2
        hass.config_entries.async_update_entry(entry, title=NAME)
    registry = er.async_get(hass)
    if old := registry.async_get_entity_id("number", DOMAIN, f"{entry.entry_id}_brightness"):
        registry.async_remove(old)  # réglage unique des versions 1.0 et 1.1
    await async_setup_card(hass)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    manager.async_start()
    entry.async_on_unload(manager.async_stop)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: WakeConfigEntry) -> bool:
    if unloaded := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        await entry.runtime_data.store.async_save(entry.runtime_data.data())
    return unloaded


async def async_remove_entry(hass: HomeAssistant, entry: WakeConfigEntry) -> None:
    await Store(hass, 1, f"{DOMAIN}.{entry.entry_id}").async_remove()
    await async_remove_card(hass)
