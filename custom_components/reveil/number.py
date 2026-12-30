"""Intensité des lumières au réveil."""

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import WakeConfigEntry
from .entity import WakeEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: WakeConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    async_add_entities([Brightness(entry.runtime_data, "brightness", "number.reveil_intensite")])


class Brightness(WakeEntity, NumberEntity):
    _attr_native_min_value = 5
    _attr_native_max_value = 100
    _attr_native_step = 5
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_mode = NumberMode.SLIDER

    @property
    def native_value(self) -> int:
        return self.manager.brightness

    async def async_set_native_value(self, value: float) -> None:
        self.manager.set_brightness(value)
