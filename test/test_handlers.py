"""Unit coverage for the handlers added/changed by issue #64.

The public-IP lookup is mocked and the PHAL network manager is a bus
responder, so these tests need no internet access or wireless adapter.
"""
import unittest
from unittest.mock import MagicMock, patch

import requests
from ovos_bus_client.message import Message
from ovos_bus_client.session import Session
from ovos_utils.fakebus import FakeBus

from ovos_skill_ip import IPSkill


def _make_skill():
    bus = FakeBus()
    skill = IPSkill()
    skill._startup(bus, "ovos-skill-ip.openvoiceos")
    skill.speak_dialog = MagicMock()
    skill.speak = MagicMock()
    return skill


class TestPublicIP(unittest.TestCase):
    def test_public_ip_success(self):
        skill = _make_skill()
        with patch("ovos_skill_ip.requests.get") as mock_get:
            mock_get.return_value = MagicMock(text="8.8.8.8")
            mock_get.return_value.raise_for_status = MagicMock()
            skill.handle_query_public_IP(MagicMock())
        skill.speak_dialog.assert_called_once()
        dialog, data = skill.speak_dialog.call_args[0][0], skill.speak_dialog.call_args[0][1]
        self.assertEqual(dialog, "my_public_ip")
        self.assertEqual(data["ip"], "8 dot 8 dot 8 dot 8")

    def test_public_ip_network_error_speaks_error_dialog(self):
        skill = _make_skill()
        with patch("ovos_skill_ip.requests.get",
                   side_effect=requests.exceptions.ConnectionError()):
            skill.handle_query_public_IP(MagicMock())
        skill.speak_dialog.assert_called_once_with("public_ip_error")

    def test_public_ip_timeout_speaks_error_dialog(self):
        skill = _make_skill()
        with patch("ovos_skill_ip.requests.get",
                   side_effect=requests.exceptions.Timeout()):
            skill.handle_query_public_IP(MagicMock())
        skill.speak_dialog.assert_called_once_with("public_ip_error")


class TestNetworkInfoFromPHAL(unittest.TestCase):
    """The skill reports what the device PHAL answers on the bus."""

    def _ask(self, handler, info, session_id="sat-session"):
        skill = _make_skill()
        requests_seen = []

        def respond(message):
            requests_seen.append(message)
            if info is not None:
                skill.bus.emit(message.response(info))

        skill.bus.on("ovos.phal.nm.get.info", respond)
        message = Message("recognizer_loop:utterance", {},
                          {"session": Session(session_id).serialize()})
        getattr(skill, handler)(message)
        return skill, requests_seen

    def test_ip_single_interface(self):
        skill, _ = self._ask("handle_query_IP",
                             {"interfaces": {"wlan0": "192.168.1.5"},
                              "ssid": "Home", "signal": 70})
        skill.speak_dialog.assert_called_once_with(
            "my_address_is", {"ip": "192 dot 168 dot 1 dot 5"}, wait=True)

    def test_ip_many_interfaces(self):
        skill, _ = self._ask("handle_query_IP",
                             {"interfaces": {"eth0": "10.0.0.2", "wlan0": "10.0.0.3"},
                              "ssid": None, "signal": None})
        self.assertEqual(
            [c.args for c in skill.speak_dialog.call_args_list],
            [("my_address_on_x_is_y", {"interface": "eth0", "ip": "10 dot 0 dot 0 dot 2"}),
             ("my_address_on_x_is_y", {"interface": "wlan0", "ip": "10 dot 0 dot 0 dot 3"})])

    def test_ip_no_interfaces(self):
        skill, _ = self._ask("handle_query_IP",
                             {"interfaces": {}, "ssid": None, "signal": None})
        skill.speak_dialog.assert_called_once_with("no_network_connection")

    def test_ip_no_response(self):
        with patch("ovos_skill_ip.NETWORK_INFO_TIMEOUT", 0.1):
            skill, _ = self._ask("handle_query_IP", None)
        skill.speak_dialog.assert_called_once_with("network_info_unavailable")

    def test_request_carries_the_session_and_swaps_source_and_destination(self):
        skill = _make_skill()
        seen = []

        def respond(message):
            seen.append(message)
            skill.bus.emit(message.response(
                {"interfaces": {}, "ssid": None, "signal": None}))

        skill.bus.on("ovos.phal.nm.get.info", respond)
        utterance = Message("recognizer_loop:utterance", {},
                            {"source": "sat::1",
                             "destination": "hivemind-ovos-agent-plugin",
                             "session": Session("satellite-42").serialize()})
        skill.handle_query_IP(utterance)
        self.assertEqual(len(seen), 1)
        context = seen[0].context
        self.assertEqual(context["session"]["session_id"], "satellite-42")
        self.assertEqual(context["destination"], "sat::1")
        self.assertEqual(context["source"], "hivemind-ovos-agent-plugin")

    def test_ssid_spoken(self):
        skill, _ = self._ask("handle_SSID_query",
                             {"interfaces": {"wlan0": "192.168.1.5"},
                              "ssid": "MyNetwork", "signal": 70})
        skill.speak.assert_called_once_with("MyNetwork")
        skill.speak_dialog.assert_not_called()

    def test_ssid_none_means_wired(self):
        skill, _ = self._ask("handle_SSID_query",
                             {"interfaces": {"eth0": "192.168.1.5"},
                              "ssid": None, "signal": None})
        skill.speak_dialog.assert_called_once_with("ethernet_connection")

    def test_ssid_no_response(self):
        with patch("ovos_skill_ip.NETWORK_INFO_TIMEOUT", 0.1):
            skill, _ = self._ask("handle_SSID_query", None)
        skill.speak_dialog.assert_called_once_with("network_info_unavailable")

    def test_wifi_signal_percent(self):
        skill, _ = self._ask("handle_wifi_signal_query",
                             {"interfaces": {"wlan0": "192.168.1.5"},
                              "ssid": "MyNetwork", "signal": 70})
        skill.speak_dialog.assert_called_once_with("wifi_signal_quality",
                                                   {"quality": "70%"})

    def test_wifi_signal_none_means_wired(self):
        skill, _ = self._ask("handle_wifi_signal_query",
                             {"interfaces": {"eth0": "192.168.1.5"},
                              "ssid": None, "signal": None})
        skill.speak_dialog.assert_called_once_with("ethernet_connection")

    def test_wifi_signal_no_network(self):
        skill, _ = self._ask("handle_wifi_signal_query",
                             {"interfaces": {}, "ssid": None, "signal": None})
        skill.speak_dialog.assert_called_once_with("no_network_connection")

    def test_last_digits(self):
        skill, _ = self._ask("handle_query_last_part_IP",
                             {"interfaces": {"wlan0": "192.168.1.57"},
                              "ssid": "Home", "signal": 70})
        skill.speak_dialog.assert_called_once_with(
            "last_digits", data={"digits": "57"}, wait=True)


if __name__ == "__main__":
    unittest.main()
