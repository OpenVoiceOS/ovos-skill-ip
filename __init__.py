# Copyright 2017 Mycroft AI Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
import requests
from ovos_workshop.decorators import intent_handler
from ovos_workshop.skills import OVOSSkill

PUBLIC_IP_URL = "https://api.ipify.org"
PUBLIC_IP_TIMEOUT = 3
NETWORK_INFO_TIMEOUT = 3


class IPSkill(OVOSSkill):

    def get_network_info(self, message):
        """Ask the PHAL of the device that heard the utterance for its network.

        Returns:
            (dict or None) {"interfaces": {device: ipv4}, "ssid": str or None,
            "signal": int or None}, or None when no PHAL answers.
        """
        response = self.bus.wait_for_response(
            message.forward("ovos.phal.nm.get.info"),
            "ovos.phal.nm.get.info.response",
            timeout=NETWORK_INFO_TIMEOUT)
        return response.data if response else None

    @intent_handler("ip.intent")
    def handle_query_IP(self, message):
        info = self.get_network_info(message)
        if info is None:
            self.speak_dialog("network_info_unavailable")
            return
        addr = dict(info["interfaces"])
        dot = self.dialog_renderer.render("dot")

        if len(addr) == 0:
            self.speak_dialog("no_network_connection")
            return
        elif len(addr) == 1:
            self.enclosure.deactivate_mouth_events()
            iface, ip = addr.popitem()
            self.gui_show(ip)
            ip_spoken = ip.replace(".", " " + dot + " ")
            self.speak_dialog("my_address_is",
                              {'ip': ip_spoken}, wait=True)
        else:
            self.enclosure.deactivate_mouth_events()
            for iface in addr:
                ip = addr[iface]
                self.gui_show(ip)
                ip_spoken = ip.replace(".", " " + dot + " ")
                self.speak_dialog("my_address_on_x_is_y",
                                  {'interface': iface, 'ip': ip_spoken},
                                  wait=True)

        self.enclosure.activate_mouth_events()
        self.enclosure.mouth_reset()

    @intent_handler("what_ssid.intent")
    def handle_SSID_query(self, message):
        info = self.get_network_info(message)
        if info is None:
            self.speak_dialog("network_info_unavailable")
        elif not info["interfaces"]:
            self.speak_dialog("no_network_connection")
        elif info["ssid"]:
            self.speak(info["ssid"])
        else:
            self.speak_dialog("ethernet_connection")

    @intent_handler("wifi_signal.intent")
    def handle_wifi_signal_query(self, message):
        info = self.get_network_info(message)
        if info is None:
            self.speak_dialog("network_info_unavailable")
        elif not info["interfaces"]:
            self.speak_dialog("no_network_connection")
        elif info["signal"] is not None:
            self.speak_dialog("wifi_signal_quality",
                              {"quality": f"{info['signal']}%"})
        else:
            self.speak_dialog("ethernet_connection")

    @intent_handler("public_ip.intent")
    def handle_query_public_IP(self, message):
        try:
            response = requests.get(PUBLIC_IP_URL, timeout=PUBLIC_IP_TIMEOUT)
            response.raise_for_status()
            ip = response.text.strip()
        except requests.exceptions.RequestException:
            self.speak_dialog("public_ip_error")
            return

        dot = self.dialog_renderer.render("dot")
        ip_spoken = ip.replace(".", " " + dot + " ")
        self.gui_show(ip)
        self.speak_dialog("my_public_ip", {"ip": ip_spoken})

    @intent_handler("last_ip_digits.intent")
    def handle_query_last_part_IP(self, message):
        ip = None
        info = self.get_network_info(message)
        if info is None:
            self.speak_dialog("network_info_unavailable")
            return
        addr = info["interfaces"]
        if len(addr) == 0:
            self.speak_dialog("no_network_connection")
            return

        self.enclosure.deactivate_mouth_events()
        if "wlan0" in addr:
            # Wifi is probably the one we're looking for
            ip = addr['wlan0']
        elif "eth0" in addr:
            # If there's no wifi report the eth0
            ip = addr['eth0']
        elif len(addr) == 1:
            # If none of the above matches and there's only one device
            ip = list(addr.values())[0]

        if ip:
            self.gui_show(ip)
            self.speak_last_digits(ip)
        else:
            # Ok now I don't know, I'll just report them all
            self.speak_multiple_last_digits(addr)

        self.enclosure.activate_mouth_events()
        self.enclosure.mouth_reset()

    def gui_show(self, ip):
        self.gui.show_text(ip)
        self.enclosure.mouth_text(ip)

    def speak_last_digits(self, ip):
        ip_end = ip.split(".")[-1]
        self.gui_show(ip_end)
        self.speak_dialog("last_digits", data={"digits": ip_end}, wait=True)

    def speak_multiple_last_digits(self, addr):
        for key in addr:
            ip_end = addr[key].split(".")[-1]
            self.gui_show(ip_end)
            self.speak_dialog("last_digits_device",
                              data={'device': key, 'digits': ip_end},
                              wait=True)
