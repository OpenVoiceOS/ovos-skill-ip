# Bus messages

<!-- agent-hint
covers: the PHAL request and response, and the HiveMind setup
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

The skill makes the request with `message.reply`. The request keeps the session of the utterance and swaps `source` and `destination`. The skill waits a maximum of 3 seconds for the response.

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

On HiveMind, the skill runs on the server. The `destination` of the request is the satellite that sent the utterance. The satellite needs PHAL and the network plugin.

The response goes from the satellite to the server, so the server must permit that message type. Run this command on the server:

```bash
hivemind-core allow-msg ovos.phal.nm.get.info.response <node_id>
```

The skill takes the first response that arrives on the server bus. If PHAL on the server also has the network plugin, it answers the same request. The skill can then report the network of the server. To get the data of the satellite, do not install the plugin on the server.

---

[← Prev](voice-commands.md) · [Home](index.md)
