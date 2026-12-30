"""Constantes de l'intégration Lumières au réveil."""

from homeassistant.const import Platform

DOMAIN = "reveil"  # gardé malgré le changement de nom : les automatisations des iPhone appellent reveil.wake
NAME = "Lumières au réveil"
VERSION = "1.3.0"
PLATFORMS = [Platform.BUTTON, Platform.SENSOR, Platform.SWITCH]

CARD_FILE = "reveil-card.js"
CARD_URL = f"/{DOMAIN}/{CARD_FILE}"

CONF_LIGHTS = "lights"
CONF_LEVELS = "levels"  # luminosité de chaque lumière, en %
CONF_PERSONS = "persons"
CONF_START = "start"  # plage où un réveil est pris en compte
CONF_END = "end"
CONF_DAYLIGHT = "skip_daylight"
CONF_PRESENCE = "skip_away"

DEFAULTS = {
    CONF_LIGHTS: [], CONF_LEVELS: {}, CONF_PERSONS: [], CONF_START: "05:00:00", CONF_END: "11:00:00", CONF_DAYLIGHT: True,
    CONF_PRESENCE: True,
}
BRIGHTNESS = 80  # luminosité d'une lumière tant qu'elle n'est pas réglée

STAGES = ["pret", "allume", "pause"]
EVENT = f"{DOMAIN}_evenement"
