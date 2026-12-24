# Voice commands

<!-- agent-hint
covers: the five intents, their dialogs, the answers and the languages
source: __init__.py, locale/
generated: no
verify: python3 docs/check_examples.py
see: bus-messages.md
-->

This page tells you what to say and what the skill answers. The skill id is `ovos-skill-ip.openvoiceos`.

## Intents

| Intent file | Example (en-US) | Dialog files |
| :--- | :--- | :--- |
| `ip.intent` | "how do I find my ip address" | `my_address_is`, `my_address_on_x_is_y`, `network_info_unavailable`, `no_network_connection` |
| `public_ip.intent` | "what ip am I online with" | `my_public_ip`, `public_ip_error` |
| `last_ip_digits.intent` | "what is the end of my ip" | `last_digits`, `last_digits_device`, `network_info_unavailable`, `no_network_connection` |
| `what_ssid.intent` | "what is the name of the wifi" | `ethernet_connection`, `network_info_unavailable`, `no_network_connection` |
| `wifi_signal.intent` | "how good is my wifi connection" | `ethernet_connection`, `network_info_unavailable`, `no_network_connection`, `wifi_signal_quality` |

The files in `locale/<language>/` hold the sentences and the answers.

## Local IP address

The skill asks PHAL for the addresses of the machine that runs OpenVoiceOS (see [bus messages](bus-messages.md)).

- With one network device, the skill says its address.
- With more than one network device, the skill says each address with the name of the device. The list can hold virtual devices, for example Docker bridges ([issue #32](https://github.com/OpenVoiceOS/ovos-skill-ip/issues/32)).

## Last number of the address

The skill selects one address in this order:

1. The address of `wlan0`.
2. The address of `eth0`.
3. The address of the only network device.

If no rule applies, the skill says the last number of each address with the name of the device.

## Wi-Fi network and signal

For the network name, the skill says the name that PHAL gives. For the signal, it says the value as a percentage, for example "70%". If PHAL reports a network device but no Wi-Fi data, the skill says that the connection is wired.

## Public IP address

The skill asks `https://api.ipify.org`. The request has a timeout of 3 seconds. The timeout applies to each connection attempt and to each wait for data. It does not limit the total time. If the request fails, the answer is "I could not reach the internet to check the public address".

The request comes from the machine that runs the skill. The answer is the public address of the network of that machine. On HiveMind, that machine is the server, not the satellite.

## Errors

| Condition | Answer (en-US) |
| :--- | :--- |
| PHAL does not answer in 3 seconds | "I could not get the network information." |
| PHAL reports no network device | "I'm not connected to a network" |

## Screen and faceplate

For the address questions, the skill also sends the address, or its last number, to the GUI and to the faceplate text of the device. For the network name and the signal, it only speaks.

## Languages

The example is a sentence for the local IP address. The last column tells you if the language has the `network_info_unavailable` dialog file.

| Language | Example | Dialog for no PHAL answer |
| :--- | :--- | :--- |
| pt-PT | "qual é o meu endereço IP" | yes |
| pt-BR | "que IP o aparelho tem" | no |
| es-CO | "cuál es mi dirección IP" | no |
| fr-FR | "quelle est mon IP" | no |
| it-IT | "qual è il mio indirizzo IP" | no |
| de-DE | "wie lautet meine IP-Adresse" | no |
| nl-NL | "wat is mijn ip adres" | no |
| da-DK | "hvad er min IP-adresse" | no |
| kab | "acu i d IP-inu deg uẓeṭṭa-inu" | no |
| hi-IN | not supported | not supported |
| bn-IN | not supported | not supported |
| mwr | not supported | not supported |
| ca-ES | "quina ip tinc" | no |
| cs-CZ | "co je moje IP" | no |
| en-US | "what's my ip address" | yes |
| es-ES | "cuál es la IP del dispositivo" | no |
| eu-ES | "zein da gailuaren IP helbidea" | no |
| fa-IR | "آی پی من در شبکه محلی چیست" | no |
| gl-ES | "que IP teño dentro da rede" | no |
| oc-FR | "quina ip ai" | no |
| pl-PL | "podaj IP tego urządzenia" | no |
| ru-RU | "как узнать мой IP адрес" | no |
| sv-SE | "vilken ip har du" | no |

In a language with "no" in the last column, the skill says the text `network_info_unavailable` when PHAL does not answer ([issue #119](https://github.com/OpenVoiceOS/ovos-skill-ip/issues/119)).

---

[Home](index.md) · [Next →](bus-messages.md)
