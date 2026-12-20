"""Regression tests for concurrent wireless host refreshes."""

from types import SimpleNamespace
from unittest import TestCase

from custom_components.mikrotik_router.coordinator import MikrotikCoordinator


class TestWirelessHosts(TestCase):
    def test_tracker_sees_previous_snapshot_until_all_modules_finish(self):
        old = "02:00:00:00:00:01"
        first = "02:00:00:00:00:02"
        second = "02:00:00:00:00:03"
        ds = {"wireless_hosts": {old: {}}}
        observed = []

        def query(path, **kwargs):
            # Sample what a concurrent reader sees at each blocking API call.
            observed.append(set(ds["wireless_hosts"]))
            mac = first if path.startswith("/interface/wifi/") else second
            return [{"mac-address": mac, "interface": "wifi1", "ap": False}]

        coordinator = SimpleNamespace(
            ds=ds,
            api=SimpleNamespace(query=query),
            _wifimodules=["wifi", "wireless"],
        )
        MikrotikCoordinator.get_wireless_hosts(coordinator)

        self.assertEqual(observed, [{old}, {old}])
        self.assertEqual(set(ds["wireless_hosts"]), {first, second})

    def test_empty_registration_table_clears_previous_hosts(self):
        coordinator = SimpleNamespace(
            ds={"wireless_hosts": {"02:00:00:00:00:01": {}}},
            api=SimpleNamespace(query=lambda *args, **kwargs: None),
            _wifimodules=["wifi"],
        )
        MikrotikCoordinator.get_wireless_hosts(coordinator)

        self.assertEqual(coordinator.ds["wireless_hosts"], {})
