"""Transcribed base references from Schneider DIA3ED2111202EN v4.0, pp. 16–18.

Suffix columns are terminal identifiers from Schneider sheets 1724026,
1724027 and 1724028. Analog terminals share the base digital pool.
"""

# reference, supply group, digital input suffixes, analog suffixes,
# digital output suffixes, output technology, display, FBD
BASE_ROWS = (
    ("SR2A101BD", "BD", "123456", "", "1234", "relay", True, False),
    ("SR2A101FU", "FU", "123456", "", "1234", "relay", True, False),
    ("SR2A201BD", "BD", "123456789ABC", "BC", "12345678", "relay", True, False),
    ("SR2A201E", "E", "123456789ABC", "", "12345678", "relay", True, False),
    ("SR2A201FU", "FU", "123456789ABC", "", "12345678", "relay", True, False),
    ("SR2B121B", "B", "12345678", "", "1234", "relay", True, True),
    ("SR2B121BD", "BD", "1234BCDE", "BCDE", "1234", "relay", True, True),
    ("SR2B121FU", "FU", "12345678", "", "1234", "relay", True, True),
    ("SR2B121JD", "JD", "1234BCDE", "BCDE", "1234", "relay", True, True),
    ("SR2B122BD", "BD", "1234BCDE", "BCDE", "1234", "transistor", True, True),
    ("SR2B201B", "B", "123456789ABC", "", "12345678", "relay", True, True),
    ("SR2B201BD", "BD", "123456BCDEFG", "BCDEFG", "12345678", "relay", True, True),
    ("SR2B201FU", "FU", "123456789ABC", "", "12345678", "relay", True, True),
    ("SR2B201JD", "JD", "123456BCDEFG", "BCDEFG", "12345678", "relay", True, True),
    # The installed catalog and wiring sheet agree despite the p. 16 table.
    ("SR2B202BD", "BD", "123456BCDEFG", "BCDEFG", "12345678", "transistor", True, True),
    ("SR2D101BD", "BD", "123456", "", "1234", "relay", False, False),
    ("SR2D101FU", "FU", "123456", "", "1234", "relay", False, False),
    ("SR2D201BD", "BD", "123456789ABC", "BC", "12345678", "relay", False, False),
    ("SR2D201FU", "FU", "123456789ABC", "", "12345678", "relay", False, False),
    ("SR2E121B", "B", "12345678", "", "1234", "relay", False, True),
    ("SR2E121BD", "BD", "1234BCDE", "BCDE", "1234", "relay", False, True),
    ("SR2E121FU", "FU", "12345678", "", "1234", "relay", False, True),
    ("SR2E201B", "B", "123456789ABC", "", "12345678", "relay", False, True),
    ("SR2E201BD", "BD", "123456BCDEFG", "BCDEFG", "12345678", "relay", False, True),
    ("SR2E201FU", "FU", "123456789ABC", "", "12345678", "relay", False, True),
    ("SR3B101B", "B", "123456", "", "1234", "relay", True, True),
    ("SR3B101BD", "BD", "12BCDE", "BCDE", "1234", "relay", True, True),
    ("SR3B101FU", "FU", "123456", "", "1234", "relay", True, True),
    ("SR3B102BD", "BD", "12BCDE", "BCDE", "1234", "transistor", True, True),
    ("SR3B261B", "B", "123456789ABCDEFG", "", "123456789A", "relay", True, True),
    ("SR3B261BD", "BD", "123456789ABCDEFG", "BCDEFG", "123456789A", "relay", True, True),
    ("SR3B261FU", "FU", "123456789ABCDEFG", "", "123456789A", "relay", True, True),
    ("SR3B261JD", "JD", "123456789ABCDEFG", "BCDEFG", "123456789A", "relay", True, True),
    ("SR3B262BD", "BD", "123456789ABCDEFG", "BCDEFG", "123456789A", "transistor", True, True),
)

SUPPLY = {"B": "24 V AC", "E": "48 V AC", "FU": "100–240 V AC", "JD": "12 V DC", "BD": "24 V DC"}

# Lifecycle declarations are market-specific. Absence here means unverified.
LIFECYCLE = {
    "SR2B202BD": ("discontinued", "2020-07-22", "https://www.se.com/my/en/product/SR2B202BD/"),
    "SR2D201FU": ("discontinued", "2024-12-01", "https://www.se.com/za/en/product/SR2D201FU/"),
    "SR2D201BD": ("discontinued", "2015-04-10", "https://www.se.com/nz/en/product/SR2D201BD/"),
    "SR2E121BD": ("discontinued", "2024-12-01", "https://www.se.com/za/en/product/SR2E121BD/"),
    "SR2E121FU": ("discontinued", "2024-12-01", "https://www.se.com/za/en/product/SR2E121FU/"),
    "SR2E201BD": ("discontinued", "2024-12-01", "https://www.se.com/za/en/product/SR2E201BD/"),
}
