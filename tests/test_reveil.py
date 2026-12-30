"""Tests dans un vrai cœur Home Assistant."""
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest
import voluptuous as vol
import yaml
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry, async_capture_events, async_fire_time_changed,
)

from custom_components.reveil.const import CARD_FILE, VERSION

D = "reveil"
S = "sensor.reveil_etat"
TZ = ZoneInfo("Europe/Paris")
A, B = "person.a", "person.b"
LAMP, STRIP, PLUG = "light.lampe", "light.ruban", "switch.prise"
OPTIONS = {"lights": [LAMP, STRIP, PLUG], "persons": [A, B], "start": "05:00:00", "end": "11:00:00", "skip_daylight": True, "skip_away": True}


@pytest.fixture(autouse=True)
def _custom(enable_custom_integrations):
    yield


@pytest.fixture
async def ha(hass, freezer):
    """Mardi 29 décembre 2026, 22 h, à Forges : le soleil se lève vers 8 h 40."""
    await hass.config.async_set_time_zone("Europe/Paris")
    hass.config.latitude, hass.config.longitude = 48.4, 2.95
    freezer.move_to(datetime(2026, 12, 29, 22, 0, tzinfo=TZ))
    hass.states.async_set(LAMP, "off", {"friendly_name": "Lampe", "supported_color_modes": ["brightness"], "supported_features": 32})
    hass.states.async_set(STRIP, "off", {"friendly_name": "Ruban", "supported_color_modes": ["color_temp"]})
    hass.states.async_set(PLUG, "off", {"friendly_name": "Prise"})
    hass.states.async_set(A, "home", {"friendly_name": "Paul"})
    hass.states.async_set(B, "home", {"friendly_name": "Léa"})
    return hass


def mock_lights(hass):
    hass.calls = []

    async def switch(call):
        hass.calls.append(call)
        for e in call.data["entity_id"]:
            attrs = dict(hass.states.get(e).attributes)
            on = call.service == "turn_on"
            attrs["brightness"] = round(call.data.get("brightness_pct", 100) * 2.55) if on else None
            hass.states.async_set(e, "on" if on else "off", attrs)

    for domain in ("light", "switch"):
        for service in ("turn_on", "turn_off"):
            hass.services.async_register(domain, service, switch)


async def setup(hass, **options):
    e = MockConfigEntry(domain=D, title="Réveil", options={**OPTIONS, **options})
    e.add_to_hass(hass)
    assert await hass.config_entries.async_setup(e.entry_id)
    await hass.async_block_till_done()
    mock_lights(hass)  # après : l'intégration charge le vrai domaine switch
    return e


async def at(hass, freezer, day, hour, minute=0):
    freezer.move_to(datetime(2026, 12, day, hour, minute, tzinfo=TZ))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()


async def call(hass, name, person=None, **data):
    await hass.services.async_call(D, name, {**({"person": person} if person else {}), **data}, blocking=True)
    await hass.async_block_till_done()


def on(hass):
    return [e for e in (LAMP, STRIP, PLUG) if hass.states.get(e).state == "on"]


def pct(hass, e):
    return round((hass.states.get(e).attributes.get("brightness") or 0) / 2.55)


def attr(hass, key):
    return hass.states.get(S).attributes[key]


def person(hass, i):
    return attr(hass, "people")[i]


async def test_ring_turns_everything_on(ha, freezer):
    await setup(ha)
    events = async_capture_events(ha, "reveil_evenement")
    assert ha.states.get(S).state == "pret"
    await at(ha, freezer, 30, 6, 45)
    assert ha.calls == []
    await call(ha, "wake", A)
    assert on(ha) == [LAMP, STRIP, PLUG] and pct(ha, LAMP) == pct(ha, STRIP) == 80
    assert len(ha.calls) == 2  # une seule commande par type : aucune montée
    assert ha.states.get(S).state == "allume" and person(ha, 0)["result"] == "allume"
    await at(ha, freezer, 30, 6, 47)
    await call(ha, "wake", A)  # le même réveil est arrêté
    assert person(ha, 0)["result"] == "allume" and len(events) == 1
    await ha.services.async_call("light", "turn_off", {"entity_id": [LAMP]}, blocking=True)
    await call(ha, "wake", B)
    assert LAMP not in on(ha) and person(ha, 1)["result"] == "deja"
    # Tout est éteint à la main : la carte le voit et un nouveau réveil rallume.
    await ha.services.async_call("light", "turn_off", {"entity_id": [STRIP]}, blocking=True)
    assert ha.states.get(S).state == "allume"  # la prise est encore allumée
    ha.states.async_set(PLUG, "off", {"friendly_name": "Prise"})
    await ha.async_block_till_done()
    assert ha.states.get(S).state == "pret"
    await call(ha, "wake", A)
    assert len(on(ha)) == 3 and ha.states.get(S).state == "allume"
    await at(ha, freezer, 30, 11)
    assert ha.states.get(S).state == "pret"
    await ha.services.async_call("light", "turn_off", {"entity_id": [LAMP]}, blocking=True)
    await at(ha, freezer, 31, 6, 45)
    await call(ha, "wake", A)
    assert LAMP in on(ha) and [e.data["result"] for e in events] == ["allume", "deja", "allume", "allume"]


async def test_level_per_light(ha, freezer):
    e = await setup(ha)
    assert [x["level"] for x in attr(ha, "lights")] == [80, 80, None]
    await call(ha, "configure", levels={LAMP: 35})
    await call(ha, "configure", levels={STRIP: 100})
    assert [x["level"] for x in attr(ha, "lights")] == [35, 100, None]
    await ha.config_entries.async_reload(e.entry_id)
    await ha.async_block_till_done()
    mock_lights(ha)
    await at(ha, freezer, 30, 6, 45)
    await call(ha, "wake", A)
    assert (pct(ha, LAMP), pct(ha, STRIP)) == (35, 100) and PLUG in on(ha)
    with pytest.raises(vol.Invalid):
        await call(ha, "configure", levels={LAMP: 0})


async def test_upgrade_from_1_1(ha, hass_storage, freezer):
    """La luminosité commune est reprise, et son entité disparaît."""
    e = MockConfigEntry(domain=D, title="Réveil", options=OPTIONS)
    e.add_to_hass(ha)
    hass_storage[f"{D}.{e.entry_id}"] = {"version": 1, "key": f"{D}.{e.entry_id}", "data": {
        "active": True, "brightness": 45, "done_on": None, "seen": {}}}
    er.async_get(ha).async_get_or_create("number", D, f"{e.entry_id}_brightness", config_entry=e)
    assert await ha.config_entries.async_setup(e.entry_id)
    await ha.async_block_till_done()
    assert [x["level"] for x in attr(ha, "lights")] == [45, 45, None] and e.title == "Lumières au réveil"
    assert er.async_get(ha).async_get_entity_id("number", D, f"{e.entry_id}_brightness") is None


async def test_mqtt_account_ignored(ha):
    ha.states.async_set("person.compte", "unknown", {"friendly_name": "Thomas MQTT"})
    await setup(ha, persons=[A, "person.compte", "person.thomas_mqtt"])
    assert [p["id"] for p in attr(ha, "people")] == [A]


async def test_light_already_on_is_kept(ha, freezer):
    await setup(ha)
    ha.states.async_set(STRIP, "on", {**ha.states.get(STRIP).attributes, "brightness": 25})
    await at(ha, freezer, 30, 6, 45)
    await call(ha, "wake", A)
    assert pct(ha, STRIP) == 10 and pct(ha, LAMP) == 80


async def test_refusals(ha, freezer):
    await setup(ha)
    await call(ha, "wake", A)
    assert person(ha, 0)["result"] == "heure"
    ha.states.async_set(A, "not_home", {"friendly_name": "Paul"})
    await at(ha, freezer, 30, 6, 45)
    await call(ha, "wake", A)
    assert person(ha, 0)["result"] == "absent" and person(ha, 0)["away"]
    await at(ha, freezer, 30, 9)
    await call(ha, "wake", B)
    assert person(ha, 1)["result"] == "jour" and ha.calls == []
    with pytest.raises(ServiceValidationError):
        await call(ha, "wake", "person.c")
    await at(ha, freezer, 31, 7)
    await call(ha, "wake", B)  # l'absence de l'un n'empêche pas l'autre
    assert len(on(ha)) == 3


async def test_conditions_off_and_unknown_presence(ha, freezer):
    await setup(ha, skip_daylight=False)
    ha.states.async_set(A, "unknown")
    await at(ha, freezer, 30, 10)
    await call(ha, "wake", A)
    assert len(on(ha)) == 3


@pytest.mark.parametrize("start,end,hour,lit", [
    ("05:00:00", "11:00:00", 4, False), ("05:00:00", "11:00:00", 5, True), ("05:00:00", "11:00:00", 11, False),
    ("05:00:00", "11:00:00", 13, False), ("05:00:00", "11:00:00", 15, False), ("22:00:00", "06:00:00", 23, True),
    ("22:00:00", "06:00:00", 3, True), ("22:00:00", "06:00:00", 6, False),
])
async def test_range(ha, freezer, start, end, hour, lit):
    await setup(ha, start=start, end=end, skip_daylight=False)
    await at(ha, freezer, 31, hour)
    await call(ha, "wake", A)
    assert bool(on(ha)) == lit and person(ha, 0)["result"] == ("allume" if lit else "heure")


async def test_away_ignored(ha, freezer):
    await setup(ha, skip_away=False)
    ha.states.async_set(A, "not_home")
    await at(ha, freezer, 30, 6)
    await call(ha, "wake", A)
    assert len(on(ha)) == 3


async def test_pause(ha, freezer):
    e = await setup(ha)
    manager = e.runtime_data
    manager.set_active(False)
    await at(ha, freezer, 30, 6, 45)
    await call(ha, "wake", A)
    assert ha.states.get("switch.reveil_actif").state == "off" and ha.states.get(S).state == "pause"
    assert ha.calls == [] and person(ha, 0)["result"] == "pause"
    manager.set_active(True)
    await call(ha, "wake", A)
    assert len(on(ha)) == 3


async def test_try(ha, freezer):
    await setup(ha)
    ha.states.async_set(STRIP, "on", {**ha.states.get(STRIP).attributes, "brightness": 25})
    await ha.services.async_call("button", "press", {"entity_id": "button.reveil_essayer"}, blocking=True)
    await ha.async_block_till_done()
    assert len(on(ha)) == 3 and pct(ha, STRIP) == 80
    await ha.services.async_call("light", "turn_off", {"entity_id": [LAMP, STRIP]}, blocking=True)
    await at(ha, freezer, 30, 6, 45)
    await call(ha, "wake", A)  # l'essai ne compte pas comme un réveil
    assert len(on(ha)) == 3


async def test_install_then_configure(ha, freezer):
    ha.states.async_set("person.mqtt", "unknown")
    flow = await ha.config_entries.flow.async_init(D, context={"source": "user"})
    done = await ha.config_entries.flow.async_configure(flow["flow_id"], {})
    await ha.async_block_till_done()
    mock_lights(ha)
    entry = done["result"]
    assert attr(ha, "lights") == [] and [p["id"] for p in attr(ha, "people")] == [A, B]
    assert (attr(ha, "start"), attr(ha, "end")) == ("05:00", "11:00")
    await at(ha, freezer, 30, 6, 45)
    await call(ha, "wake", A)
    assert person(ha, 0)["result"] == "vide" and ha.states.get(S).state == "pret"
    await call(ha, "configure", lights=[LAMP, PLUG], persons=[A], start="06:00", end="09:30", skip_daylight=False)
    assert [x["id"] for x in attr(ha, "lights")] == [LAMP, PLUG] and len(attr(ha, "people")) == 1
    assert (attr(ha, "start"), attr(ha, "end"), attr(ha, "skip_daylight"), attr(ha, "skip_away")) == ("06:00", "09:30", False, True)
    ha.states.async_set(PLUG, "on", {"friendly_name": "Prise"})  # suivie sans rechargement
    await ha.async_block_till_done()
    assert attr(ha, "lights")[1]["on"]
    await call(ha, "wake", A)
    assert on(ha) == [LAMP, PLUG]
    for bad in ({"start": "09:30"}, {"end": "06:00"}):
        with pytest.raises(ServiceValidationError):
            await call(ha, "configure", **bad)
    with pytest.raises(vol.Invalid):
        await call(ha, "configure", lights=["cover.volet"])
    assert await ha.config_entries.async_reload(entry.entry_id)
    await ha.async_block_till_done()
    assert attr(ha, "end") == "09:30" and len(attr(ha, "lights")) == 2
    assert await ha.config_entries.async_remove(entry.entry_id)


def test_files():
    root = Path(__file__).parents[1] / "custom_components" / D
    assert json.loads((root / "manifest.json").read_text())["version"] == VERSION
    assert f'VERSION = "{VERSION}"' in (root / "frontend" / CARD_FILE).read_text()
    fr, en = (json.loads((root / "translations" / f"{x}.json").read_text()) for x in ("fr", "en"))

    def keys(d):
        return {k: keys(v) if isinstance(v, dict) else 0 for k, v in d.items()}
    assert keys(fr) == keys(en)
    assert set(yaml.safe_load((root / "services.yaml").read_text())) == set(fr["services"])
