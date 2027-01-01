"""Shared lighting and material controls for the surface studies."""

from scene import light, material, setting, start


def studio(*, style=4, other=4, eye=(0, -8, 1.7), **settings):
    start(
        eye=eye,
        ambient=(0.18, 0.24, 0.35),
        sun=None,
        settings="tourbillonsettings",
        **{
            "Rings": style,
            "Wheels": other,
            "Highlight strength": 160,
            "Highlight size": 32,
            "Brushed stretch": 94,
            "Metal colour": 30,
            **settings,
        },
    )
    light(
        "Lamp",
        "Lamp",
        (1, 0.9, 0.73),
        (-2, -4, 4),
        **{"Lamp power": 95.0, "Lamp reach": 22.0, "Lamp shadows": 0},
    )
    light(
        "Rim",
        "Lamp",
        (0.16, 0.55, 0.92),
        (3, 2, 2),
        **{"Lamp power": 65.0, "Lamp reach": 15.0, "Lamp shadows": 0},
    )
    return "wave 5 * INDEXOF_X_POS {Lamp} write-actor-mailbox\n"


def metal(name, color, group=0):
    mat = material(name, color)
    mat["wf_shader"] = "METL"
    mat["wf_GRUP"] = group
    mat["wf_SHIN"] = 1.0
    return mat


def switch(field, a, b):
    get, put = setting(field, a)
    return f"action if {get} {a} = if {b} else {a} then {put} then 4096 pressed if {a} {put} then\n"
