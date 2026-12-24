# Bus messages

<!-- agent-hint
covers: the PHAL request and response, and the limit on HiveMind
source: __init__.py, test/test_handlers.py
generated: no
verify: python3 docs/check_examples.py
see: voice-commands.md
-->

This page is for you if you write a network plugin for PHAL or use a HiveMind satellite. It lists the messages that the skill uses to get the network data.

## Request and response

| Message | Direction |
| :--- | :--- |
| `ovos.phal.nm.get.info` | The skill sends it |
| `ovos.phal.nm.get.info.response` | A PHAL plugin sends it |

The skill makes the request with `message.reply`. The request keeps the session of the intent message. It swaps the `source` and `destination` of that message. The skill waits a maximum of 3 seconds for the response.

Four intents use this request: `ip.intent`, `last_ip_digits.intent`, `what_ssid.intent` and `wifi_signal.intent`.

## Response data

A plugin must send all three keys.

| Key | Value |
| :--- | :--- |
| `interfaces` | A map of device name to IPv4 address |
| `ssid` | The name of the Wi-Fi network, or `null` |
| `signal` | The Wi-Fi signal in percent as an integer, or `null` |

Example:

```json
{"interfaces": {"wlan0": "192.168.1.5"}, "ssid": "Home", "signal": 70}
```

## HiveMind

On HiveMind, the skill runs on the server. The request does not reach the satellite ([issue #118](https://github.com/OpenVoiceOS/ovos-skill-ip/issues/118)). If PHAL on the server has the network plugin, the skill reports the network of the server. If it does not, the skill cannot get the network data. See [Errors](voice-commands.md#errors).

---

[← Prev](voice-commands.md) · [Home](index.md)
