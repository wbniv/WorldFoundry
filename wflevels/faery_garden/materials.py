"""Garden surfaces and the costumes worn by each household."""

from pathlib import Path

HERE = Path(__file__).resolve().parent
TILES = ("moss", "pond", "oak", "stone")
PALETTE = {
    name: tuple(bytes.fromhex(rgb))
    for name, rgb in dict(
        lotus="d1afff",
        violet="a077ef",
        narcissus="fff1a2",
        orange="f87b42",
        dahlia="ffc257",
        lemon="fff3a1",
        wine="753342",
        coral="ff829d",
        ink="152141",
        ivory="ffe7ab",
        rim="cd8427",
        gold="ffbd44",
        sun="fff178",
        leaf="4a9c39",
        lime="a4d548",
        dark="245530",
        pine="183f32",
        sage="476f57",
        foam="b6f8ef",
        stream="41bed8",
        blue="319adf",
        sky="92eaff",
        plum="7a479d",
        lilac="c39afd",
        pink="f271a5",
        rose="c63767",
        blush="ffbcd6",
        red="c53732",
        peach="ff955e",
        cream="fff1d6",
        white="fffafd",
        straw="deb775",
        skin="ffc095",
        tan="b76e47",
        brown="693b27",
        wood="854525",
        umber="372022",
        teal="186575",
        pearl="e9fdff",
        fog="8885b7",
        lavender="bcb0db",
    ).items()
}


def make():
    from PIL import Image
    import costumes
    from layout import RESIDENTS

    costumes.make(RESIDENTS, PALETTE).save(HERE / "silk.tga")

    with Image.open(HERE / "textures/irradiance.png") as lightmap:
        if lightmap.size != (1024, 512):
            raise ValueError("Invalid garden lightmap size")
        lightmap.convert("RGB").transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(
            HERE / "irradiance.tga"
        )
    for name, size in [
        ("textures/garden.png", (1024, 1024)),
        ("textures/haze.png", (1024, 256)),
    ]:
        with Image.open(HERE / name) as source:
            if source.mode != "RGB" or source.size != size:
                raise ValueError(f"{name} must be an RGB texture at {size}")
            source.save(HERE / Path(name).with_suffix(".tga").name)


if __name__ == "__main__":
    make()
