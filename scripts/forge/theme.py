"""Colour tokens. Two themes, one identity.

Electric blue has only 1.7:1 contrast on white, so in the light theme it is kept
for filled shapes and a darker sibling (`accent_text`) carries text and thin lines.
"""

DARK = dict(
    name="dark",
    bg="#080B12", raised="#0E1420", line="#1C2738", line2="#31445C",
    text="#E6EDF3", muted="#93A3B8", accent="#00D9FF", accent_text="#00D9FF",
    tint="#0B2A36", silver="#E6EDF3", mid="#3C8FC2", slate="#5C708A",
    glow=0.22, pattern=0.55,
)
LIGHT = dict(
    name="light",
    bg="#EDF2F6", raised="#FFFFFF", line="#CBD7E2", line2="#9DB0C2",
    text="#080B12", muted="#48586B", accent="#00D9FF", accent_text="#006A82",
    tint="#C9F3FC", silver="#080B12", mid="#2E7FB0", slate="#8296AB",
    glow=0.30, pattern=0.75,
)
THEMES = (DARK, LIGHT)
