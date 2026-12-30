"""État du réveil, qui porte aussi les données lues par la carte."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.const import MATCH_ALL
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import WakeConfigEntry
from .const import CONF_DAYLIGHT, CONF_END, CONF_PRESENCE, CONF_START, DOMAIN, STAGES
from .entity import WakeEntity


async def async_setup_entry(
    hass: HomeAssistant, entry: WakeConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    async_add_entities([StageSensor(entry.runtime_data, "stage", "sensor.reveil_etat")])


class StageSensor(WakeEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = STAGES
    _unrecorded_attributes = frozenset({MATCH_ALL})

    @property
    def native_value(self) -> str:
        return self.manager.stage

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        m = self.manager
        return {
            "integration": DOMAIN,
            "people": m.people(),
            "lights": m.lights(),
            "brightness": m.brightness,
            "start": m.option(CONF_START)[:5],
            "end": m.option(CONF_END)[:5],
            "skip_daylight": m.option(CONF_DAYLIGHT),
            "skip_away": m.option(CONF_PRESENCE),
        }
