"""Quay dyes and rig constants, shared by the six adult traders."""

from __future__ import annotations

from portrait import FACE
from tailoring import ROLES

PEOPLE = tuple(f"Owner{i}" for i in range(1, 7))
TOOLS = tuple(f"Tool{i}" for i in range(1, 7))

# Skin, blush, deep hair, base hair, reflected light, iris.
COMPLEXIONS = (
    "B9704F 844035 201D32 302643 7F5D78 188E96",
    "ECB68F B15A41 702D22 AC532D F2BE85 66503E",
    "EABC8B B25A4C 1C1F29 24353A 507376 617739",
    "AB6B57 7A3932 736476 C5ACB7 FBF3D6 6B508D",
    "824534 5B2B2E 271E2C 49313A 8D603B C77639",
    "CD845B 863F34 434056 948E90 E9D7BA 2F6486",
)
# Coat, facing, binding, scarf, shadow, accent, trousers.
YARNS = (
    "B33F51 F98C75 682C45 199291 144D61 FEE5BD 283D57",
    "A54826 D46E27 65353A F7AF3C C6571E FFF1BE 663D3D",
    "2B6955 65944A 234341 A0C63F 426840 FFF4AF 30433D",
    "613876 99639D 372C57 DB667B 813754 FFE493 3A2848",
    "37414A C78A3D 342630 D78D24 853827 FBE0A3 363244",
    "1B597D 1F8AA3 163151 F27F3A 923436 F4DFB0 243855",
)
for label, skin, wear in zip(PEOPLE, COMPLEXIONS, YARNS, strict=True):
    FACE[label] = skin.split()
    ROLES[label] = wear.split()

CRIMSON = "Fabric_Coral_A5233A"
CORAL = "Fabric_Murex_E45954"
PINK = "Fabric_Saltwater_FC9D81"
FOAM = "Fabric_Seafoam_93ECD0"
IVORY = "Fabric_Tallow_FFEAC3"
HEMP = "Fabric_Rope_B57743"
WHEAT = "Fabric_Wheat_F0B446"
RUST = "Fabric_Spice_B64524"
CLOVE = "Fabric_Ochre_D2692F"
SAND = "Fabric_Rye_F6CE75"
INK = "Fabric_Tar_273146"
GREEN = "Fabric_Bay_25644A"
BAY = "Fabric_Meander_3D8C67"
MOSS = "Fabric_Basil_85B444"
BERRY = "Fabric_Berry_C13F61"
AMETHYST = "Fabric_Hyacinth_754884"
LILAC = "Fabric_Thrift_BF88B7"
PURPLE = "Fabric_Mulberry_493257"
ROSE = "Fabric_Madder_E86177"
VELVET = "Fabric_RedVelvet_953C58"
OCHRE = "Fabric_Bronze_F5A52D"
COAL = "Leather_Soot_3B2630"
SCALE = "Leather_Anvil_914527"
GILT = "Brass_Fleet_FFC757"
PEARL = "Eye_Moon_FFF0C8"
NACRE = "Eye_BluePearl_78E6DE"
SEAL = "Paint_Tar_1F3542"
LACQUER = "Paint_Gunwale_154D6B"
CYAN = "Fabric_Mackerel_35B5C6"
SEA = "Fabric_Sound_1D637E"
FROST = "Fabric_Frost_A5DFD5"
SILK = "Hair_Wool_D3CEBD"
STEEL = "Metal_Ash_535366"
TIN = "Metal_Polish_C7E1D8"
LEAF = "Leaf_Tarragon_7BB552"
MINT = "Leaf_BitterGreen_287B58"
FLAX = "Wood_Heel_C77A44"
EYE = "Glass_SmokyBlue_193C5D"
BROWN = "Wood_Shell_7E4530"
# Waxed deck boots, warm russet leather and the greens of a river garden.
HIDES = (
    "Leather_Prawn_662533",
    "Leather_Tawny_854020",
    "Leather_Marsh_40513F",
    "Leather_Birch_743943",
    "Leather_Foundry_3E3030",
    "Leather_Sea_1E3E54",
)
WELTS = (
    "Leather_Coral_DB8655",
    "Leather_Caramel_BC6341",
    "Leather_Bramble_B17747",
    "Leather_Madder_C97559",
    "Leather_Fire_BC5A25",
    "Leather_Cloud_82ABAC",
)
