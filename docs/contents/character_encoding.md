
# Character Sets and Encodings

Computer systems represent textual data using numerical mapping schemes known as character sets and character encodings. Historically, the inability of early encoding methods to accommodate expanding linguistic and technical requirements drove the development of new standards. This document outlines the evolution, structure, and technical properties of foundational character encoding schemes, progressing from 7-bit ASCII to modern Unicode transformation formats.

## 1. ASCII

ASCII (American Standard Code for Information Interchange), standardized by the American National Standards Institute (ANSI), is a foundational 7-bit character encoding scheme. It assigns unique numerical values (ranging from 0 to 127) to alphabetic, numeric, punctuation, and control characters predominantly used in American English.

### 1.1 ASCII Control Characters (Non-Printable)

Control characters (`0`–`31` and `127`) are non-printing codes originally designed to manage peripheral hardware, data transmission protocols, and text formatting.

| Dec | Hex | Abbr | Description | Dec | Hex | Abbr | Description |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **0** | `0x00` | `NUL` | Null character | **17** | `0x11` | `DC1` | Device control 1 (XON) |
| **1** | `0x01` | `SOH` | Start of heading | **18** | `0x12` | `DC2` | Device control 2 |
| **2** | `0x02` | `STX` | Start of text | **19** | `0x13` | `DC3` | Device control 3 (XOFF) |
| **3** | `0x03` | `ETX` | End of text | **20** | `0x14` | `DC4` | Device control 4 |
| **4** | `0x04` | `EOT` | End of transmission | **21** | `0x15` | `NAK` | Negative acknowledge |
| **5** | `0x05` | `ENQ` | Enquiry | **22** | `0x16` | `SYN` | Synchronous idle |
| **6** | `0x06` | `ACK` | Acknowledge | **23** | `0x17` | `ETB` | End of transmission block |
| **7** | `0x07` | `BEL` | Bell / Alert | **24** | `0x18` | `CAN` | Cancel |
| **8** | `0x08` | `BS` | Backspace | **25** | `0x19` | `EM` | End of medium |
| **9** | `0x09` | `HT` | Horizontal tab | **26** | `0x1A` | `SUB` | Substitute |
| **10** | `0x0A` | `LF` | Line feed | **27** | `0x1B` | `ESC` | Escape |
| **11** | `0x0B` | `VT` | Vertical tab | **28** | `0x1C` | `FS` | File separator |
| **12** | `0x0C` | `FF` | Form feed | **29** | `0x1D` | `GS` | Group separator |
| **13** | `0x0D` | `CR` | Carriage return | **30** | `0x1E` | `RS` | Record separator |
| **14** | `0x0E` | `SO` | Shift out | **31** | `0x1F` | `US` | Unit separator |
| **15** | `0x0F` | `SI` | Shift in | **127** | `0x7F` | `DEL` | Delete |
| **16** | `0x10` | `DLE` | Data link escape | — | — | — | — |

### 1.2 ASCII Printable Characters

Printable characters (`32`–`126`) represent visible glyphs, numerals, punctuation marks, and the space character (`SP`).

| Dec | Hex | Char | Dec | Hex | Char | Dec | Hex | Char | Dec | Hex | Char |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **32** | `0x20` | `SP` | **56** | `0x38` | `8` | **80** | `0x50` | `P` | **104** | `0x68` | `h` |
| **33** | `0x21` | `!` | **57** | `0x39` | `9` | **81** | `0x51` | `Q` | **105** | `0x69` | `i` |
| **34** | `0x22` | `"` | **58** | `0x3A` | `:` | **82** | `0x52` | `R` | **106** | `0x6A` | `j` |
| **35** | `0x23` | `#` | **59** | `0x3B` | `;` | **83** | `0x53` | `S` | **107** | `0x6B` | `k` |
| **36** | `0x24` | `$` | **60** | `0x3C` | `<` | **84** | `0x54` | `T` | **108** | `0x6C` | `l` |
| **37** | `0x25` | `%` | **61** | `0x3D` | `=` | **85** | `0x55` | `U` | **109** | `0x6D` | `m` |
| **38** | `0x26` | `&` | **62** | `0x3E` | `>` | **86** | `0x56` | `V` | **110** | `0x6E` | `n` |
| **39** | `0x27` | `'` | **63** | `0x3F` | `?` | **87** | `0x57` | `W` | **111** | `0x6F` | `o` |
| **40** | `0x28` | `(` | **64** | `0x40` | `@` | **88** | `0x58` | `X` | **112** | `0x70` | `p` |
| **41** | `0x29` | `)` | **65** | `0x41` | `A` | **89** | `0x59` | `Y` | **113** | `0x71` | `q` |
| **42** | `0x2A` | `*` | **66** | `0x42` | `B` | **90** | `0x5A` | `Z` | **114** | `0x72` | `r` |
| **43** | `0x2B` | `+` | **67** | `0x43` | `C` | **91** | `0x5B` | `[` | **115** | `0x73` | `s` |
| **44** | `0x2C` | `,` | **68** | `0x44` | `D` | **92** | `0x5C` | `\\` | **116** | `0x74` | `t` |
| **45** | `0x2D` | `-` | **69** | `0x45` | `E` | **93** | `0x5D` | `]` | **117** | `0x75` | `u` |
| **46** | `0x2E` | `.` | **70** | `0x46` | `F` | **94** | `0x5E` | `^` | **118** | `0x76` | `v` |
| **47** | `0x2F` | `/` | **71** | `0x47` | `G` | **95** | `0x5F` | `_` | **119** | `0x77` | `w` |
| **48** | `0x30` | `0` | **72** | `0x48` | `H` | **96** | `0x60` | `` ` `` | **120** | `0x78` | `x` |
| **49** | `0x31` | `1` | **73** | `0x49` | `I` | **97** | `0x61` | `a` | **121** | `0x79` | `y` |
| **50** | `0x32` | `2` | **74** | `0x4A` | `J` | **98** | `0x62` | `b` | **122** | `0x7A` | `z` |
| **51** | `0x33` | `3` | **75** | `0x4B` | `K` | **99** | `0x63` | `c` | **123** | `0x7B` | `{` |
| **52** | `0x34` | `4` | **76** | `0x4C` | `L` | **100** | `0x64` | `d` | **124** | `0x7C` | `\|` |
| **53** | `0x35` | `5` | **77** | `0x4D` | `M` | **101** | `0x65` | `e` | **125** | `0x7D` | `}` |
| **54** | `0x36` | `6` | **78** | `0x4E` | `N` | **102** | `0x66` | `f` | **126** | `0x7E` | `~` |
| **55** | `0x37` | `7` | **79** | `0x4F` | `O` | **103** | `0x67` | `g` | — | — | — |





```{note}
When an ASCII character is stored within a standard 8-bit byte, its most significant bit (MSB) is always 0, restricting its decimal value to the range 0–127 (0x00–0x7F).
```

## 2. ISO 8859

Because modern computing architectures store data in 8-bit bytes (capable of representing 256 distinct values), the upper 128 values (128–255) left unused by 7-bit ASCII were leveraged to support additional scripts. ISO 8859 is a family of single-byte, 8-bit character encodings developed by the International Organization for Standardization (ISO) as direct extensions of ASCII.
The standard is divided into numbered parts (ISO 8859-n), each tailored to specific regional language groups:

* ISO 8859-1 (Latin-1): Covers most Western European languages (defining 191 printable characters).

* ISO 8859-2 (Latin-2): Covers Central and Eastern European languages.

* ISO 8859-5: Covers Cyrillic alphabets.


```{Warning}
ISO 8859-1 is frequently, though imprecisely, referred to as "Extended ASCII." While its first 128 code points (0x00–0x7F) are identical to US-ASCII, "Extended ASCII" is an informal umbrella term that can refer to various incompatible vendor-specific code pages (such as Windows-1252 or IBM Code Page 437).
```

Limitations: Single-byte encodings like ISO 8859 cannot represent writing systems requiring more than 256 symbols (such as East Asian scripts), nor can they simultaneously display text from incompatible language families within a single document without switching character sets. 

```{tip}
Decoding text with an unintended character encoding results in mojibake (文字化け)—garbled text caused by the systematic replacement of intended characters with unrelated symbols.
```

## 3. Unicode and the Universal Character Set (UCS)

By the late 1980s, fragmented regional encodings (such as ASCII, Latin-1, and Shift JIS) proved insufficient for globalized computing. Two independent initiatives emerged to establish a single, universal character repertoire:

* **ISO 10646**: Developed by ISO, defining the Universal Character Set (UCS).
* **The Unicode Project**: Developed by the Unicode Consortium, an industry group of multilingual software manufacturers.

In 1991, both organizations agreed to synchronize their code tables so that character assignments remain identical across both standards. While both bodies continue to publish their respective standards independently, all versions since Unicode 2.0 maintain strict backward compatibility: new characters are added, but existing character assignments are never removed or renamed.

```{note}
Both Unicode and UCS are abstract coded character sets, not byte-level encodings. They map characters to abstract integer values known as code points (typically written in hexadecimal notation, such as U+00A9). How these code points are serialized into bytes for storage or transmission is determined by a specific character encoding form.
```

(Note: Unicode also reserves specific ranges for custom, non-standardized characters, such as the primary Private Use Area spanning U+E000 to U+F8FF.)

## 4. UCS Encodings (UCS-2 and UCS-4)

To serialize Unicode code points into computer memory, the ISO 10646 standard initially defined two fixed-width encodings:

* UCS-2: Represents characters using a fixed sequence of 2 bytes (16 bits).
* UCS-4: Represents characters using a fixed sequence of 4 bytes (32 bits).

By default, these formats follow the big-endian convention (most significant byte first). An ASCII or Latin-1 file can be converted to UCS-2 or UCS-4 by prepending one or three 0x00 null bytes, respectively, to each existing byte. To distinguish between big-endian and little-endian byte orders in multi-byte streams, systems often prepend a Byte Order Mark (BOM) using the character U+FEFF (Zero Width No-Break Space), as its byte-swapped counterpart (U+FFFE) is guaranteed to be an invalid Unicode character.
Limitations in Unix Environments: Fixed-width encodings like UCS-2 and UCS-4 are poorly suited for external text files, filenames, and environment variables in Unix-like operating systems. Because multi-byte characters frequently contain embedded 0x00 (null) or 0x2F (/) bytes, they break traditional C-style null-terminated string processing and standard POSIX file utilities.

## 5. UTF-8 (Unicode Transformation Format)

To overcome the limitations of fixed-width encodings while supporting the entire Unicode repertoire, Ken Thompson and Rob Pike designed UTF-8 (standardized in RFC 3629 and ISO 10646). UTF-8 is a variable-width encoding capable of representing all 1,112,064 valid Unicode code points (U+0000 to U+10FFFF) using sequences of one to four 8-bit bytes.

### Key Architectural Properties

• ASCII Compatibility: Code points U+0000 through U+007F are encoded as single bytes (0x00–0x7F) with the MSB set to 0. Consequently, any valid 7-bit ASCII file is automatically a valid UTF-8 file with identical byte values.

• C-String Safety: Non-ASCII code points (> U+007F) are encoded as multi-byte sequences in which every byte has its MSB set to 1 (>= 0x80). Because no ASCII byte (0x00–0x7F) can ever appear inside a multi-byte sequence, UTF-8 safely preserves null-terminated strings (\0) and path delimiters (/).

• Self-Synchronization: The leading byte of a multi-byte sequence indicates the exact total byte length of the character (0xC2–0xDF for 2 bytes, 0xE0–0xEF for 3 bytes, and 0xF0–0xF4 for 4 bytes), while all trailing continuation bytes fall strictly within 0x80–0xBF. This allows parsers to easily locate character boundaries even if bytes are corrupted or dropped.

• Lexicographical Ordering: The binary sorting order of UTF-8 byte sequences preserves the exact code-point sorting order of big-endian UCS-4.

• Reserved Bytes: The byte values 0xC0, 0xC1, and 0xF5–0xFF never appear in valid UTF-8 streams.

### Bit Layout and Encoding Structure

In UTF-8, the bits of a character's binary code point are distributed into the x bit positions of the following byte templates (with the rightmost x representing the least significant bit):

| Code Point Range     | Byte 1   | Byte 2   | Byte 3   | Byte 4   | Free Bits |
| -------------------- | -------- | -------- | -------- | -------- | --------- |
| `U+0000 – U+007F`    | 0xxxxxxx | —        | —        | —        | 7         |
| `U+0080 – U+07FF`    | 110xxxxx | 10xxxxxx | -        | -        | 11        |
| `U+0800 – U+FFFF`    | 1110xxxx | 10xxxxxx | 10xxxxxx | -        | 16        |
| `U+10000 – U+10FFFF` | 11110xxx | 10xxxxxx | 10xxxxxx | 10xxxxxx | 21        |

(Note: Early specifications theoretically allowed 5- and 6-byte sequences up to U+7FFFFFFF, but RFC 3629 restricted UTF-8 to a maximum of 4 bytes to align strictly with the UTF-16 addressable range of U+10FFFF.)

Encoding Examples

* Copyright Sign (U+00A9): Binary 1010 1001 requires 11 free bits (2 bytes) \(\rightarrow \) 11000010 10101001 (0xC2 0xA9).

* Not Equal To (U+2260): Binary 0010 0010 0110 0000 requires 16 free bits (3 bytes) \(\rightarrow \) 11100010 10001001 10100000 (0xE2 0x89 0xA0).

```{Warning}
Security Note (Overlong Encodings): A compliant UTF-8 decoder must strictly enforce the shortest-form rule and reject overlong sequences (e.g., encoding U+000A as 0xC0 0x8A instead of 0x0A). Accepting overlong encodings creates severe security vulnerabilities by allowing malicious inputs to bypass ASCII-based sanitization filters (such as directory traversal checks for ../).
```
