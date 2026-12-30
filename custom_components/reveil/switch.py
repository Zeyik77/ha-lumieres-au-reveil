"""Mise en pause."""

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import WakeConfigEntry
from .entity import WakeEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: WakeConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    async_add_entities([ActiveSwitch(entry.runtime_data, "active", "switch.reveil_actif")])


class ActiveSwitch(WakeEntity, SwitchEntity):
    @property
    def is_on(self) -> bool:
        return self.manager.active

    async def async_turn_on(self, **kwargs: Any) -> None:
        self.manager.set_active(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        self.manager.set_active(False)
