"""Constantes de l'intégration Réveil."""

from homeassistant.const import Platform

DOMAIN = "reveil"
VERSION = "1.0.0"
PLATFORMS = [Platform.BUTTON, Platform.NUMBER, Platform.SENSOR, Platform.SWITCH]

CARD_FILE = "reveil-card.js"
CARD_URL = f"/{DOMAIN}/{CARD_FILE}"

CONF_LIGHTS = "lights"
CONF_PERSONS = "persons"
CONF_START = "start"  # plage où un réveil est pris en compte
CONF_END = "end"
CONF_DAYLIGHT = "skip_daylight"
CONF_PRESENCE = "skip_away"

DEFAULTS = {
    CONF_LIGHTS: [], CONF_PERSONS: [], CONF_START: "05:00:00", CONF_END: "11:00:00", CONF_DAYLIGHT: True,
    CONF_PRESENCE: True,
}
BRIGHTNESS = 80  # intensité de départ, réglable ensuite sur la carte

STAGES = ["pret", "allume", "pause"]
EVENT = f"{DOMAIN}_evenement"
