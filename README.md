# <img src='https://raw.githack.com/FortAwesome/Font-Awesome/master/svgs/solid/info-circle.svg' card_color='#22a7f0' width='50' height='50' style='vertical-align:bottom'/> Device IP Address
Network connection information

## About
This skill reports the [IP address](https://en.wikipedia.org/wiki/IP_address) of the device. It answers with the address and shows it on screen, if the device has a display.

## Install
```bash
pip install ovos-skill-ip
```

## Requirements
The skill asks the PHAL of the device for its network information. The device needs [ovos-PHAL-plugin-network-manager](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-network-manager), or a plugin with the same bus API (`ovos.phal.nm.get.info`). On a HiveMind satellite, allow the response message on the server: `hivemind-core allow-msg ovos.phal.nm.get.info.response <node_id>`.

## Examples
* "What's your network address?"
* "What's your IP address?"
* "Tell me your IP address"
* "Tell me your network address"
* "What network are you connected to?"

## Related projects
* [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop) - the skill framework this skill runs on
* [OpenVoiceOS](https://github.com/OpenVoiceOS) - the org that maintains this skill

## Credits
Mycroft AI (@MycroftAI)

## Category
**Configuration**

## Tags
#IP-address
#IPaddress
#network-address
#network
#system
