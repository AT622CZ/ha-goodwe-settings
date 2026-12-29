"""Převzetí entit od dřívější samostatné integrace alarmů."""
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.config_entries import ConfigEntryDisabler, ConfigEntryState
from homeassistant.helpers import device_registry as dr, entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry


@pytest.fixture(autouse=True)
def _prostredi(enable_custom_integrations):
    with patch("custom_components.goodwe_nastaveni.alarmy.hlidac.Hlidac.async_start"), patch(
        "homeassistant.components.panel_custom.async_register_panel", AsyncMock()
    ), patch("homeassistant.components.frontend.async_remove_panel"):
        yield


async def test_prevzeti(hass, caplog, hass_storage):
    hass_storage["goodwe_alarmy.SN"] = {"version": 1, "key": "goodwe_alarmy.SN", "data": {
        "format": "g3", "last_read": "2026-12-29T10:00:00+00:00", "records": []}}
    hass.config.components.update({"frontend", "panel_custom"})
    hass.config.language = "cs"
    g = MockConfigEntry(domain="goodwe", unique_id="SN", title="GoodWe")
    g.add_to_hass(hass)
    g.mock_state(hass, ConfigEntryState.LOADED)
    g.runtime_data = SimpleNamespace(inverter=None, coordinator=None)
    stara = MockConfigEntry(domain="goodwe_alarmy")
    stara.add_to_hass(hass)
    zar, ent = dr.async_get(hass), er.async_get(hass)
    d = zar.async_get_or_create(config_entry_id=stara.entry_id, identifiers={("goodwe_alarmy", "SN")}, name="GoodWe alarmy")
    zar.async_update_device(d.id, name_by_user="Moje")
    s = ent.async_get_or_create("sensor", "goodwe_alarmy", "SN_posledni_alarm", config_entry=stara, device_id=d.id,
                                suggested_object_id="goodwe_alarmy_posledni_alarm")
    nova = MockConfigEntry(domain="goodwe_nastaveni")
    nova.add_to_hass(hass)

    assert await hass.config_entries.async_setup(nova.entry_id)       # stará běží: nic se nezdvojí
    assert nova.runtime_data == [] and "Disable the separate" in caplog.text
    assert ent.async_get(s.entity_id).platform == "goodwe_alarmy" and not hass.states.async_all("sensor")

    with patch.object(hass.config_entries, "async_reload", AsyncMock(return_value=True)):
        await hass.config_entries.async_set_disabled_by(stara.entry_id, ConfigEntryDisabler.USER)
    assert ent.async_get(s.entity_id).disabled_by
    for _ in range(2):                                                 # podruhé už není co převádět
        assert await hass.config_entries.async_reload(nova.entry_id)
        await hass.async_block_till_done()
        e = ent.async_get(s.entity_id)
        assert (e.id, e.platform, e.config_entry_id, e.disabled_by) == (s.id, "goodwe_nastaveni", nova.entry_id, None)
        z = zar.async_get(d.id)
        assert z.identifiers == {("goodwe_nastaveni", "SN")} and z.config_entries == {nova.entry_id}
        assert z.name_by_user == "Moje" and z.disabled_by is None and e.device_id == d.id
        assert hass.states.get(s.entity_id).state == "Žádný"           # uložená data starší integrace platí dál
        assert len(er.async_entries_for_config_entry(ent, nova.entry_id)) == 11

    assert await hass.config_entries.async_remove(stara.entry_id)
    await hass.async_block_till_done()
    assert ent.async_get(s.entity_id) and zar.async_get(d.id)
