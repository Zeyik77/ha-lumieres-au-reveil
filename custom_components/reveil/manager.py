"""Réveils reçus des iPhone et allumage des lumières."""

from __future__ import annotations

from collections.abc import Callable
from datetime import time
from typing import Any

from homeassistant.components.light import ATTR_BRIGHTNESS_PCT, ATTR_SUPPORTED_COLOR_MODES, brightness_supported
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_ENTITY_ID, STATE_HOME, STATE_ON, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import CALLBACK_TYPE, HomeAssistant, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.event import async_track_state_change_event, async_track_time_change
from homeassistant.helpers.storage import Store
from homeassistant.helpers.sun import is_up
from homeassistant.util import dt as dt_util

from .const import (
    BRIGHTNESS, CONF_DAYLIGHT, CONF_END, CONF_LEVELS, CONF_LIGHTS, CONF_PERSONS, CONF_PRESENCE, CONF_START, DEFAULTS, DOMAIN,
    EVENT,
)


def is_real_person(hass: HomeAssistant, entity_id: str) -> bool:
    """Écarte les comptes techniques : Home Assistant crée une personne pour l'utilisateur du courtier MQTT."""
    state = hass.states.get(entity_id)
    return "mqtt" not in f"{entity_id} {state.name if state else ''}".lower()


class WakeManager:
    """Source unique de vérité, partagée par les entités, les actions et la carte."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.store: Store[dict[str, Any]] = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}")
        self.active = True
        self.brightness = BRIGHTNESS  # valeur commune des versions 1.0 et 1.1, pour les lumières pas encore réglées
        self.done_on: str | None = None  # jour du dernier allumage par un réveil
        self.seen: dict[str, dict[str, str]] = {}  # personne -> dernière sonnerie reçue et son résultat
        self._listeners: list[Callable[[], None]] = []
        self._unsubs: list[CALLBACK_TYPE] = []

    # --- cycle de vie -------------------------------------------------------------------------------------------

    async def async_load(self) -> None:
        if data := await self.store.async_load():
            self.active, self.brightness = data["active"], data["brightness"]
            self.done_on, self.seen = data["done_on"], data["seen"]

    @callback
    def async_start(self) -> None:
        end = dt_util.parse_time(self.option(CONF_END))
        self._unsubs += [
            async_track_state_change_event(
                self.hass, [*self.option(CONF_LIGHTS), *self.persons], self._on_change
            ),
            async_track_time_change(self.hass, self._on_change, hour=0, minute=0, second=0),
            async_track_time_change(self.hass, self._on_change, hour=end.hour, minute=end.minute, second=0),
        ]

    @callback
    def async_stop(self) -> None:
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()

    @callback
    def async_listen(self, listener: Callable[[], None]) -> CALLBACK_TYPE:
        self._listeners.append(listener)
        return lambda: self._listeners.remove(listener)

    @callback
    def _on_change(self, _: Any = None) -> None:
        for listener in list(self._listeners):
            listener()

    def data(self) -> dict[str, Any]:
        return {
            "active": self.active, "brightness": self.brightness, "done_on": self.done_on, "seen": self.seen,
        }

    @callback
    def _changed(self) -> None:
        self.store.async_delay_save(self.data, 1)
        self._on_change()

    def option(self, key: str) -> Any:
        value = self.entry.options.get(key)
        return DEFAULTS[key] if value is None else value

    # --- état ---------------------------------------------------------------------------------------------------

    @property
    def persons(self) -> list[str]:
        return [p for p in self.option(CONF_PERSONS) if is_real_person(self.hass, p)]

    @staticmethod
    def _today() -> str:
        return dt_util.now().date().isoformat()

    @property
    def stage(self) -> str:
        if not self.active:
            return "pause"
        return "allume" if self._still_lit() and self._in_range() else "pret"

    def _in_range(self) -> bool:
        """Dans la plage choisie ; elle peut passer minuit (22 h à 6 h)."""
        start, end = (dt_util.parse_time(self.option(k)) for k in (CONF_START, CONF_END))
        now = dt_util.now().time()
        return start <= now < end if start < end else now >= start or now < end

    def name(self, entity_id: str) -> str:
        state = self.hass.states.get(entity_id)
        return state.name if state else entity_id.split(".", 1)[1].replace("_", " ").capitalize()

    def _away(self, person: str) -> bool:
        state = self.hass.states.get(person)
        known = state and state.state not in (STATE_UNKNOWN, STATE_UNAVAILABLE)
        return bool(self.option(CONF_PRESENCE) and known and state.state != STATE_HOME)

    def people(self) -> list[dict[str, Any]]:
        return [
            {"id": p, "name": self.name(p), "away": self._away(p), **self.seen.get(p, {"at": None, "result": None})}
            for p in self.persons
        ]

    def lights(self) -> list[dict[str, Any]]:
        states = ((e, self.hass.states.get(e)) for e in self.option(CONF_LIGHTS))
        return [{
            "id": e, "name": self.name(e), "on": bool(s and s.state == STATE_ON),
            "silent": not s or s.state == STATE_UNAVAILABLE,
            "level": self.level(e) if self._dimmable(e) else None,
        } for e, s in states]

    def level(self, entity_id: str) -> int:
        return self.option(CONF_LEVELS).get(entity_id, self.brightness)

    # --- commandes ----------------------------------------------------------------------------------------------

    @callback
    def configure(self, changes: dict[str, Any]) -> None:
        """Réglages faits sur la carte, appliqués sans recharger l'intégration."""
        changes = {k: v.isoformat() if isinstance(v, time) else v for k, v in changes.items()}
        if CONF_LEVELS in changes:
            changes[CONF_LEVELS] = {**self.option(CONF_LEVELS), **changes[CONF_LEVELS]}
        options = {**DEFAULTS, **self.entry.options, **changes}
        if dt_util.parse_time(options[CONF_START]) == dt_util.parse_time(options[CONF_END]):
            raise ServiceValidationError("Choisis deux heures différentes")
        self.hass.config_entries.async_update_entry(self.entry, options=options)
        self.async_stop()
        self.async_start()
        self._on_change()

    @callback
    def set_active(self, active: bool) -> None:
        self.active = active
        self._changed()

    async def async_wake(self, person: str) -> None:
        """Le réveil de cette personne sonne."""
        if person not in self.persons:
            raise ServiceValidationError(f"{person} n'est pas activé dans les réglages de la carte")
        result = self._result(person)
        if result == "deja" and self._lit_today(person):
            return  # même réveil, arrêté ou reporté après avoir sonné
        self.seen[person] = {"at": dt_util.utcnow().isoformat(), "result": result}
        if result == "allume":
            self.done_on = self._today()
        self._changed()
        self.hass.bus.async_fire(EVENT, {"person": person, "result": result})
        if result == "allume":
            # Une lumière déjà allumée garde son réglage.
            await self._turn_on([e for e in self.option(CONF_LIGHTS) if not self._is_on(e)])

    def _result(self, person: str) -> str:
        if not self.active:
            return "pause"
        if not self._in_range():
            return "heure"
        if self._still_lit():
            return "deja"
        if not self.option(CONF_LIGHTS):
            return "vide"
        if self._away(person):
            return "absent"
        return "jour" if self.option(CONF_DAYLIGHT) and is_up(self.hass) else "allume"

    def _still_lit(self) -> bool:
        """Un réveil a allumé les lumières aujourd'hui, et elles n'ont pas toutes été éteintes depuis."""
        return self.done_on == self._today() and any(self._is_on(e) for e in self.option(CONF_LIGHTS))

    def _lit_today(self, person: str) -> bool:
        seen = self.seen.get(person)
        if not seen or seen["result"] != "allume":
            return False
        return dt_util.as_local(dt_util.parse_datetime(seen["at"])).date().isoformat() == self._today()

    async def async_test(self) -> None:
        await self._turn_on(self.option(CONF_LIGHTS))

    # --- lumières -----------------------------------------------------------------------------------------------

    def _is_on(self, entity_id: str) -> bool:
        state = self.hass.states.get(entity_id)
        return bool(state and state.state == STATE_ON)

    def _dimmable(self, entity_id: str) -> bool:
        state = self.hass.states.get(entity_id)
        return bool(state and entity_id.startswith("light.")
                    and brightness_supported(state.attributes.get(ATTR_SUPPORTED_COLOR_MODES)))

    async def _turn_on(self, entities: list[str]) -> None:
        dimmable = [e for e in entities if self._dimmable(e)]
        plain = [e for e in entities if e not in dimmable]
        levels = sorted({self.level(e) for e in dimmable})
        for domain, ids, data in (
            *(("light", [e for e in dimmable if self.level(e) == n], {ATTR_BRIGHTNESS_PCT: n}) for n in levels),
            ("light", [e for e in plain if e.startswith("light.")], {}),
            ("switch", [e for e in plain if e.startswith("switch.")], {}),
        ):
            if ids:
                # Sans attendre : une ampoule qui ne répond pas ne retarde pas les autres.
                await self.hass.services.async_call(domain, "turn_on", {ATTR_ENTITY_ID: ids, **data}, blocking=False)
