"""Fixed option sets, mirroring ../hbs-brain/catalogue/catalogue.md (the 18 Nov 2026 line sheet).
Prices in USD. When the line sheet changes, update the brain's catalogue.md first, then this file.
`type` groups garments for the order form; `variant` distinguishes styles within a type (None when a type has one style).
`name` is our working name; `customer_name` is what the customer sees."""

from __future__ import annotations

from enum import Enum


class Fabric(str, Enum):
    COTTON = "cotton"  # 100% Organic Combed Cotton, Maurice Brassard
    WOOL = "wool"      # 100% Extra Fine Merino, Zegna Baruffa Cashwool


class Knit(str, Enum):
    JERSEY = "jersey"      # smooth; calming, for an active mind
    FLOAT = "float"        # soft and cushioned; calming
    BIRDSEYE = "birdseye"  # textured; a subtle kick for a laid-back nature


KNIT_LABELS = {Knit.JERSEY: "Jersey", Knit.FLOAT: "Float", Knit.BIRDSEYE: "Bird's eye"}


class Size(str, Enum):
    XS = "XS"
    S = "S"
    M = "M"
    L = "L"
    XL = "XL"
    XXL = "XXL"
    ONE = "One Size"


class Status(str, Enum):
    # Declaration order is the workflow order; sorting by status follows it (see STATUS_RANK).
    ORDERED = "ordered"      # not yet made
    READY = "ready"          # made and in the warehouse
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


STATUS_RANK = {s.value: i for i, s in enumerate(Status)}


class DispatchKind(str, Enum):
    CONSIGNMENT = "consignment"
    SALE = "sale"


class Style(str, Enum):
    # cotton
    CT_TOP_25_SS = "HBS-CT-T25S"
    CT_TUNIC_30_SS = "HBS-CT-TC30S"
    CT_TUNIC_30_LS = "HBS-CT-TC30L"
    CT_TUNIC_ALINE_30_LS = "HBS-CT-TCA30L"
    CT_DRESS_37_SS = "HBS-CT-D37SS"
    CT_DRESS_ALINE_37_LS = "HBS-CT-DA37L"
    CT_CARDIGAN_31 = "HBS-CT-C31"
    CT_CARDIGAN_38 = "HBS-CT-C38"
    CT_HOODIE = "HBS-CT-HOOD"
    CT_PANTS_WIDE = "HBS-CT-PW"
    CT_JOGGER = "HBS-CT-PJ"
    CT_SHAWL_JERSEY_LONG = "HBS-CT-SHJL"
    CT_SHAWL_JERSEY_SHORT = "HBS-CT-SHJS"
    CT_SHAWL_BIRDSEYE_LONG = "HBS-CT-SHBL"
    CT_SHAWL_BIRDSEYE_SHORT = "HBS-CT-SHBE"
    CT_VNECK_LIGHT = "HBS-CT-VSWL"
    CT_VNECK_TIGHT = "HBS-CT-VSWT"
    CT_CREWNECK = "HBS-CT-CSW"
    # wool
    WL_TUNIC_30_LS = "HBS-WL-TC30L"
    WL_TUNIC_ALINE_30_LS = "HBS-WL-TCA30L"
    WL_DRESS_37_LS = "HBS-WL-DS37L"
    WL_DRESS_ALINE_37_LS = "HBS-WL-DA37L"
    WL_CARDIGAN_31 = "HBS-WL-C31"
    WL_HOODIE_FLOAT = "HBS-WL-HF"
    WL_HOODIE_JERSEY = "HBS-WL-HJ"
    WL_PANTS_WIDE = "HBS-WL-PW"
    WL_JOGGER_FLOAT = "HBS-WL-JF"
    WL_JOGGER_JERSEY = "HBS-WL-JJ"
    WL_SHAWL_FLOAT = "HBS-WL-SF"
    WL_SHAWL_JERSEY = "HBS-WL-SJ"
    WL_BEANIE_FIRM = "HBS-WL-BF"
    WL_BEANIE_LOOSE = "HBS-WL-BL"


GARMENT_SIZES = [Size.XS, Size.S, Size.M, Size.L, Size.XL, Size.XXL]
UNI_SIZE = [Size.ONE]
J, F, B = [Knit.JERSEY], [Knit.FLOAT], [Knit.BIRDSEYE]
JF = [Knit.JERSEY, Knit.FLOAT]

# length: body length from the line sheet; shawls are length × width from the size guide. None where unknown.
# Codes the sheet splits by knit (wool hoodie/jogger/shawl) share type/variant/length, so they show as one garment
# with a knit choice. Cotton shawls: the sheet lists jersey, float and bird's eye on each; split here by code name.
_P = dict
PRODUCTS: dict[Style, dict] = {
    Style.CT_TOP_25_SS: _P(type="Top", variant="Short sleeve", length='25"', name="Top, straight — short sleeve", customer_name="Smart Top", fabric=Fabric.COTTON, knits=J, sizes=GARMENT_SIZES, price=170),
    Style.CT_TUNIC_30_SS: _P(type="Tunic", variant="Straight, short sleeve", length='30"', name="Tunic, straight — short sleeve", customer_name="Midi Straight Smart Tunic", fabric=Fabric.COTTON, knits=J, sizes=GARMENT_SIZES, price=188),
    Style.CT_TUNIC_30_LS: _P(type="Tunic", variant="Straight, long sleeve", length='30"', name="Tunic, straight — long sleeve", customer_name="Midi Straight Smart Tunic, Long Sleeve", fabric=Fabric.COTTON, knits=J, sizes=GARMENT_SIZES, price=197),
    Style.CT_TUNIC_ALINE_30_LS: _P(type="Tunic", variant="A-line, long sleeve", length='30"', name="Tunic, A-line — long sleeve", customer_name="Midi Freestyle A-Line Tunic", fabric=Fabric.COTTON, knits=J, sizes=GARMENT_SIZES, price=206),
    Style.CT_DRESS_37_SS: _P(type="Dress", variant="Straight, short sleeve", length='37"', name="Dress, straight — short sleeve", customer_name="Maxi Straight Smart Dress", fabric=Fabric.COTTON, knits=J, sizes=GARMENT_SIZES, price=233),
    Style.CT_DRESS_ALINE_37_LS: _P(type="Dress", variant="A-line, long sleeve", length='37"', name="Dress, A-line — long sleeve", customer_name="Maxi Freestyle A-Line Dress", fabric=Fabric.COTTON, knits=J, sizes=GARMENT_SIZES, price=242),
    Style.CT_CARDIGAN_31: _P(type="Cardigan", variant=None, length='31"', name="Cardigan", customer_name="Midi Cardi", fabric=Fabric.COTTON, knits=JF, sizes=GARMENT_SIZES, price=206),
    Style.CT_CARDIGAN_38: _P(type="Cardigan", variant=None, length='38"', name="Cardigan", customer_name="Maxi Cardi", fabric=Fabric.COTTON, knits=JF, sizes=GARMENT_SIZES, price=242),
    Style.CT_HOODIE: _P(type="Hoodie", variant=None, length=None, name="Hoodie", customer_name="The Soft Flexi Hood", fabric=Fabric.COTTON, knits=JF, sizes=GARMENT_SIZES, price=260),
    Style.CT_PANTS_WIDE: _P(type="Pants", variant="Wide leg", length=None, name="Pants, wide leg", customer_name="Wide-Leg Trousers", fabric=Fabric.COTTON, knits=J, sizes=GARMENT_SIZES, price=224),
    Style.CT_JOGGER: _P(type="Pants", variant="Jogger", length=None, name="Pants, jogger", customer_name="The Soft Flexi Jogger", fabric=Fabric.COTTON, knits=J, sizes=GARMENT_SIZES, price=224),
    # Long cotton shawls: missing from the 18 Nov item list (status unknown), kept until confirmed dropped.
    Style.CT_SHAWL_JERSEY_LONG: _P(type="Shawl", variant="Long", length='106 × 38"', name="Shawl, jersey — long", customer_name="The Cosy Hug Wrap", fabric=Fabric.COTTON, knits=JF, sizes=UNI_SIZE, price=296),
    Style.CT_SHAWL_BIRDSEYE_LONG: _P(type="Shawl", variant="Long", length='106 × 38"', name="Shawl, bird's eye — long", customer_name="The Cosy Hug Wrap", fabric=Fabric.COTTON, knits=B, sizes=UNI_SIZE, price=296),
    Style.CT_SHAWL_JERSEY_SHORT: _P(type="Shawl", variant="Short", length='80 × 35"', name="Shawl, jersey — short", customer_name="The Cosy Hug Wrap", fabric=Fabric.COTTON, knits=JF, sizes=UNI_SIZE, price=197),
    Style.CT_SHAWL_BIRDSEYE_SHORT: _P(type="Shawl", variant="Short", length='80 × 35"', name="Shawl, bird's eye — short", customer_name="The Cosy Hug Wrap", fabric=Fabric.COTTON, knits=B, sizes=UNI_SIZE, price=197),
    Style.CT_VNECK_LIGHT: _P(type="Sweater", variant="V-neck, light knit", length='26"', name="V-neck sweater, light knit", customer_name="V-Neck Sweater, Light Knit", fabric=Fabric.COTTON, knits=J, sizes=GARMENT_SIZES, price=116),
    Style.CT_VNECK_TIGHT: _P(type="Sweater", variant="V-neck, tight knit", length='26"', name="V-neck sweater, tight knit", customer_name="V-Neck Sweater, Tight Knit", fabric=Fabric.COTTON, knits=J, sizes=GARMENT_SIZES, price=125),
    Style.CT_CREWNECK: _P(type="Sweater", variant="Crew neck", length='26"', name="Crew-neck sweater", customer_name="Crew-Neck Sweater", fabric=Fabric.COTTON, knits=J, sizes=GARMENT_SIZES, price=125),
    Style.WL_TUNIC_30_LS: _P(type="Tunic", variant="Straight, long sleeve", length='30"', name="Tunic, straight — long sleeve", customer_name="Midi Straight Smart Tunic", fabric=Fabric.WOOL, knits=J, sizes=GARMENT_SIZES, price=278),
    Style.WL_TUNIC_ALINE_30_LS: _P(type="Tunic", variant="A-line, long sleeve", length='30"', name="Tunic, A-line — long sleeve", customer_name="Midi Freestyle A-Line Tunic", fabric=Fabric.WOOL, knits=J, sizes=GARMENT_SIZES, price=278),
    Style.WL_DRESS_37_LS: _P(type="Dress", variant="Straight, long sleeve", length='37"', name="Dress, straight — long sleeve", customer_name="Maxi Straight Smart Dress", fabric=Fabric.WOOL, knits=J, sizes=GARMENT_SIZES, price=305),
    Style.WL_DRESS_ALINE_37_LS: _P(type="Dress", variant="A-line, long sleeve", length='37"', name="Dress, A-line — long sleeve", customer_name="Maxi Freestyle A-Line Dress", fabric=Fabric.WOOL, knits=J, sizes=GARMENT_SIZES, price=314),
    Style.WL_CARDIGAN_31: _P(type="Cardigan", variant=None, length='31"', name="Cardigan", customer_name="Midi Cardi", fabric=Fabric.WOOL, knits=JF, sizes=GARMENT_SIZES, price=251),
    Style.WL_HOODIE_FLOAT: _P(type="Hoodie", variant=None, length=None, name="Hoodie", customer_name="The Soft Flexi Hood", fabric=Fabric.WOOL, knits=F, sizes=GARMENT_SIZES, price=278),
    Style.WL_HOODIE_JERSEY: _P(type="Hoodie", variant=None, length=None, name="Hoodie", customer_name="The Soft Flexi Hood", fabric=Fabric.WOOL, knits=J, sizes=GARMENT_SIZES, price=278),
    Style.WL_PANTS_WIDE: _P(type="Pants", variant="Wide leg", length=None, name="Pants, wide leg", customer_name="The Easy Flexi Trouser", fabric=Fabric.WOOL, knits=F, sizes=GARMENT_SIZES, price=260),
    Style.WL_JOGGER_FLOAT: _P(type="Pants", variant="Jogger", length=None, name="Pants, jogger", customer_name="The Soft Flexi Jogger", fabric=Fabric.WOOL, knits=F, sizes=GARMENT_SIZES, price=260),
    Style.WL_JOGGER_JERSEY: _P(type="Pants", variant="Jogger", length=None, name="Pants, jogger", customer_name="The Soft Flexi Jogger", fabric=Fabric.WOOL, knits=J, sizes=GARMENT_SIZES, price=260),
    Style.WL_SHAWL_FLOAT: _P(type="Shawl", variant="Wool", length='70 × 35"', name="Shawl, wool", customer_name="The Cosy Hug Wrap", fabric=Fabric.WOOL, knits=F, sizes=UNI_SIZE, price=287),
    Style.WL_SHAWL_JERSEY: _P(type="Shawl", variant="Wool", length='70 × 35"', name="Shawl, wool", customer_name="The Cosy Hug Wrap", fabric=Fabric.WOOL, knits=J, sizes=UNI_SIZE, price=287),
    Style.WL_BEANIE_FIRM: _P(type="Beanie", variant="Firm fit", length=None, name="Beanie, firm fit", customer_name="The Cool Warm Flexi Beanie – Firm Fit", fabric=Fabric.WOOL, knits=J, sizes=UNI_SIZE, price=71),
    Style.WL_BEANIE_LOOSE: _P(type="Beanie", variant="Loose fit", length=None, name="Beanie, loose fit", customer_name="The Cool Warm Flexi Beanie – Loose Fit", fabric=Fabric.WOOL, knits=J, sizes=UNI_SIZE, price=71),
}


class CottonColour(str, Enum):
    """value = Maurice Brassard code"""
    PALE_ROSE = "C1768"
    MAGENTA = "5214"
    LILAC = "1507"
    PALE_GREEN = "1831"
    BLUE = "4272"
    EMERALD = "5506"
    PEACOCK = "4616"
    TURQUOISE = "1510"
    AQUAMARINE = "5206"
    SIERRA = "1391"
    MEDIUM_BROWN = "1313"


class WoolColour(str, Enum):
    """value = six-digit Zegna Baruffa mill code"""
    TANGIBLE_BEIGE = "029293"
    M_LEGNO_CH = "420938"
    M_AZZUR_MB = "421225"
    GLICINE = "029277"
    MALVA = "028775"
    AVIO_CH_1 = "027047"
    AVIO_CH_2 = "028384"
    OCEANO = "029278"
    BLU_ELETTRICO = "028780"
    ROYAL_MED = "118206"
    AVIAZIONE_SC = "028156"
    VERDE_SC = "156277"
    SALVIA_CH = "028776"
    VERDE_BOSCO = "028125"
    NERO_70 = "099070"
    M_TABACCO = "442841"
    M_NOCE_SC = "441316"
    CAROTA = "028772"
    MATTONE = "029274"
    ROSSO = "008768"
    BORDO_MED = "000527"
    AZALEA = "029777"


COLOURS: dict[Fabric, type[Enum]] = {Fabric.COTTON: CottonColour, Fabric.WOOL: WoolColour}

# Eupepsia (customer-facing) colour names. Wool from the 18 Nov sheet; cotton names still to come.
COLOUR_DISPLAY_NAMES: dict[str, str] = {
    "029293": "Divine white – purifying",
    "420938": "Natural sand – peaceful",
    "421225": "Serene blue – calming",
    "029277": "Delicate lilac – uplifting",
    "028775": "Dusty lavender – elevating",
    "027047": "Powder blue – easing",
    "028384": "Azure blue – penetrating",
    "029278": "Versatile blue – invigorating",
    "028780": "Vibrant blue – moving",
    "118206": "Deep blue – reducing",
    "028156": "Sophisticated blue – cleansing",
    "156277": "Heart green – tonifying",
    "028776": "Soft sage – balancing",
    "028125": "Earth green – purifying",
    "099070": "Classic black – adaptable",
    "442841": "Caramel brown – strengthening",
    "441316": "Warm brown – grounding",
    "028772": "Saffron orange – stimulating",
    "029274": "Coppery terracotta – inspiring",
    "008768": "Stimulating red – energizing",
    "000527": "Elegant bordeaux – revitalizing",
    "029777": "Distinctive magenta – vibrating",
}

# Swatch approximations sampled from the mill colour cards (screen only; match to a physical card).
COLOUR_HEX: dict[str, str] = {
    "C1768": "#CDA5A2",
    "5214": "#8B3E6B",
    "1507": "#9A808E",
    "1831": "#9AC7AD",
    "4272": "#5674C8",
    "5506": "#469264",
    "4616": "#3B8698",
    "1510": "#529F8B",
    "5206": "#387E75",
    "1391": "#7D5733",
    "1313": "#5F3F23",
    "029293": "#EDE7CB",
    "420938": "#D1C0A9",
    "421225": "#829CBB",
    "029277": "#BBA5C3",
    "028775": "#9A8A93",
    "027047": "#687F8A",
    "028384": "#425C7B",
    "029278": "#065D81",
    "028780": "#0E2460",
    "118206": "#151D3F",
    "028156": "#3D4B55",
    "156277": "#1A2425",
    "028776": "#949E9B",
    "028125": "#232823",
    "099070": "#0C1115",
    "442841": "#705F50",
    "441316": "#564D44",
    "028772": "#B02E13",
    "029274": "#7D2B2D",
    "008768": "#88041A",
    "000527": "#481320",
    "029777": "#612849",
}


def colour_label(member: Enum) -> str:
    return member.name.replace("_", " ").title()


def styles_matching(type: str | None = None, fabric: str | None = None) -> list[str]:
    """Style codes for a garment type and/or fabric (both optional)."""
    return [
        s.value for s, p in PRODUCTS.items()
        if (type is None or p["type"] == type) and (fabric is None or p["fabric"].value == fabric)
    ]


def catalogue_json() -> dict:
    """Everything the order form needs to render its dropdowns."""
    return {
        "products": [
            {"style": s.value, "name": p["name"], "customer_name": p["customer_name"], "type": p["type"],
             "variant": p["variant"], "length": p["length"], "fabric": p["fabric"].value,
             "knits": [k.value for k in p["knits"]], "sizes": [z.value for z in p["sizes"]], "price": p["price"]}
            for s, p in PRODUCTS.items()
        ],
        "colours": {
            f.value: [{"code": c.value, "name": colour_label(c), "display_name": COLOUR_DISPLAY_NAMES.get(c.value),
                       "hex": COLOUR_HEX[c.value]} for c in enum]
            for f, enum in COLOURS.items()
        },
        "knits": [{"code": k.value, "name": KNIT_LABELS[k]} for k in Knit],
        "statuses": [s.value for s in Status],
    }


# Old style code -> (new code, knit) for migrating stored items. See ../hbs-brain/catalogue/changelog.md.
# Codes the 18 Nov sheet split by knit default to jersey; the beanie split (firm/loose fit) defaults to firm.
LEGACY_STYLES: dict[str, tuple[str, str | None]] = {
    "HBS-WL-D37L": ("HBS-WL-DS37L", "jersey"),
    "HBS-WL-A37L": ("HBS-WL-DA37L", "jersey"),
    "HBS-WL-PANW": ("HBS-WL-PW", "float"),
    "HBS-WL-HOOD": ("HBS-WL-HJ", "jersey"),
    "HBS-WL-PANJ": ("HBS-WL-JJ", "jersey"),
    "HBS-WL-SHJ": ("HBS-WL-SJ", "jersey"),
    "HBS-WL-B": ("HBS-WL-BF", "jersey"),
    "HBS-CT-D37S": ("HBS-CT-D37SS", "jersey"),
    "HBS-CT-A37L": ("HBS-CT-DA37L", "jersey"),
    "HBS-CT-PANW": ("HBS-CT-PW", "jersey"),
    "HBS-CT-PANJ": ("HBS-CT-PJ", "jersey"),
    "HBS-CT-SHBS": ("HBS-CT-SHBE", "birdseye"),
    "HBS-CL-VSW": ("HBS-CT-VSWL", "jersey"),
}
