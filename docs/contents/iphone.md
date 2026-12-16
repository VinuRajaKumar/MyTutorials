# Subtle but Tricky: An iPhone Hotspot SSID Quirk
Have you ever stared at a Linux terminal, convinced you typed your iPhone’s hotspot name correctly, only to be met with a stubborn `"No network with SSID found"` error? You are not alone.

## The Devious trap: Smart Punctuation
When connecting a Raspberry Pi or headless Linux machine to an iPhone hotspot, typing the exact network name shown on screen often fails. When iOS generates a default device name (such as "John’s iPhone"), it uses a typographic curly apostrophe (`’`, Unicode `U+2019`) instead of a standard keyboard straight apostrophe (`'`, Unicode `U+0027`). Because iOS broadcasts your device name directly as the Wi-Fi SSID, that stylized character gets embedded into the network name. To the human eye, ' and ’ look nearly identical—to a Linux terminal, they are completely different.

## How to Spot It

Before fixing the connection, you can expose the hidden Unicode character in your terminal using cat -A to reveal non-printing and multi-byte characters:
```bash
nmcli -t -f SSID device wifi list | cat -A
```

If the SSID contains a curly apostrophe, it will appear as M-bM-^@M-^Y rather than a plain '.

### Decoding M-bM-^@M-^Y

In UTF-8, the curly apostrophe (U+2019) is stored as a three-byte hex sequence: \xE2\x80\x99. The cat -A flag renders non-ASCII bytes using M- (meta, representing the high bit 0x80) and ^ (control character) notation:

| Hex Byte | Binary   | Breakdown                    | cat -A Output |
| -------- | -------- | ---------------------------- | ------------- |
| 0xE2     | 11100010 | 0x80 (M-) + 0x62 (ASCII 'b') | M-b           |
| 0x80     | 10000000 | 0x80 (M-) + 0x00 (Ctrl @)    | M-^@          |
| 0x99     | 10011001 | 0x80 (M-) + 0x19 (Ctrl Y)    | M-^Y          |


## The Fix: Speaking Your iPhone's Byte Language
To connect your Raspberry Pi (or any Linux system using NetworkManager) without renaming your iPhone, you have to pass the exact UTF-8 hex bytes directly into the SSID string using ANSI-C quoting ($'...'):

Pass the exact UTF-8 hex bytes directly into your nmcli command using ANSI-C quoting ($'...'):
```bash
sudo nmcli connection add type wifi ifname wlan0 con-name iphone-hotspot ssid $'John\xE2\x80\x99s iPhone'
sudo nmcli connection modify iphone-hotspot wifi-sec.key-mgmt wpa-psk
sudo nmcli connection modify iphone-hotspot wifi-sec.psk "password"
sudo nmcli connection up iphone-hotspot
```