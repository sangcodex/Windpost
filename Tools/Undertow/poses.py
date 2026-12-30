"""Unity local Euler angles for representative readable attack poses."""

WARDEN_READY = {
    "Body":(-7,14,2), "Head":(3,-15,-7), "ArmR":(-111,-9,11),
    "ForeR":(-14,-7,7), "ArmL":(11,-19,-8), "ForeL":(4,2,-1),
    "LegR":(10,0,0), "LegL":(-10,0,0), "ShinR":(-10,0,0), "ShinL":(10,0,0),
}
WARDEN_SLAM = {
    "Body":(24.5,-24,1), "Head":(5,15,-3), "ArmR":(-8,-3,1), "ForeR":(-6,2,0),
    "ArmL":(12,-47,0), "ForeL":(10,-22,0), "LegR":(-13,0,0), "LegL":(11,0,0),
    "ShinR":(13,0,0), "ShinL":(-11,0,0),
}
WARDEN_GUARD = {
    "Body":(4,10,0), "Head":(-3,-10,0), "ArmL":(-12,7,-5),
    "Shield":(11,0,0), "ArmR":(-11,2,2),
}
WARDEN_STAGGER = {
    "Body":(-17,4,-7), "Head":(-8,2,-16), "ArmL":(-23,-23,-24),
    "ArmR":(13,25,19), "ForeL":(13,-8,10), "LegL":(-16,0,0), "LegR":(15,0,0),
    "ShinL":(16,0,0), "ShinR":(-15,0,0),
}

CLAW_WARN = {
    "Body":(-8,0,0), "ClawL":(-31,-21,-4), "ClawR":(-29,21,3),
    "PincerL":(-53,0,0), "PincerR":(-48,0,0), "Tail":(22,0,0),
}
CLAW_STRIKE = {
    "Body":(7,0,0), "ClawL":(0,15,0), "ClawR":(0,-15,0),
    "PincerL":(7,0,0), "PincerR":(7,0,0),
}
CLAW_SWIM = {
    "Body":(-3,12,3), "ClawL":(-3,4,0), "ClawR":(4,-2,0),
    "FinL":(-34,11,0), "FinR":(25,-9,0), "LegL":(8,-8,-6),
    "LegR":(6,13,9), "Tail":(-21,0,0),
}

VEIL_OPEN = {
    "TendrilL":(0,0,-32), "TendrilR":(0,0,32),
    "TendrilF":(-36,0,0), "TendrilB":(32,0,0),
}
VEIL_PULSE = {
    "TendrilL":(0,0,12), "TendrilR":(0,0,-12),
    "TendrilF":(12,0,0), "TendrilB":(-13,0,0),
}
