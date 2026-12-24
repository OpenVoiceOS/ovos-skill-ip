# Device IP Address

<!-- agent-hint
covers: what the skill does, how to install it, what to say, what it needs
source: __init__.py, pyproject.toml, locale/
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) skill tells you the IP address of your device. It also tells you the name of the Wi-Fi network, the Wi-Fi signal strength and your public IP address.

## Install

```bash
uv pip install --prerelease=allow ovos-skill-ip
```

Run the command in the environment that runs OpenVoiceOS, and restart OpenVoiceOS. The flag is necessary because the stable release of the skill does not ask PHAL for the network data.

## Needs

- A network plugin for PHAL on the device that hears you. The skill uses [ovos-PHAL-plugin-network-manager](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-network-manager), or a plugin with the same [bus messages](docs/bus-messages.md). That plugin needs `nmcli`. The public IP question does not use the plugin.

  ```bash
  uv pip install --prerelease=allow "ovos-PHAL-plugin-network-manager>=1.4.0a1"
  ```

- An internet connection for the public IP question. The skill sends a request to `https://api.ipify.org`.
- On HiveMind, a permission for the satellite to send the answer of the plugin. See [HiveMind](docs/bus-messages.md#hivemind).

The skill keeps the default runtime requirements of ovos-workshop, which include network and internet. Some setups wait for them before they load skills. Such a setup loads this skill only when both are available.

## What to say

| You say | Result | It answers |
| :--- | :--- | :--- |
| "what's my ip address" | The local IP address | "My network I.P. address is {ip}" |
| "what is my public ip" | The public IP address | "your public address is {ip}" |
| "what does my ip address end with" | The last number of the local address | "My I.P. address ends with {digits}" |
| "what network am I on" | The name of the Wi-Fi network | The name, or "I am on a wired connection" |
| "how strong is my wifi signal" | The Wi-Fi signal in percent | "your wifi signal is at {quality}" |

The skill says each dot of an address as a word, for example "192 dot 168 dot 1 dot 5".

In other languages you can say, for example, "qual é o meu endereço IP público" (pt-PT), "cómo termina mi IP" (es-CO) or "quelle est mon IP" (fr-FR).

## Settings

The skill has no settings.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Voice commands](docs/voice-commands.md) | Each intent, its answers and the languages |
| [Bus messages](docs/bus-messages.md) | The request to PHAL, the response data and HiveMind |
| [Utility skills in the OVOS technical manual](https://openvoiceos.github.io/beta-technical-manual/skill-examples-utilities/) | This skill with the other utility skills |

## Related projects

- [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop): the skill framework that this skill uses.

## Credits

Mycroft AI

## License

[Apache-2.0](LICENSE)
