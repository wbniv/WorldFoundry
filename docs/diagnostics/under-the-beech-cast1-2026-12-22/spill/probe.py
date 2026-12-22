from pathlib import Path

D = Path("build-docker/beech-spill")


def level(extra):
    s = (D / "base.lev").read_text()
    for name in ("Skip unreachable lights",):
        key = f'''"{name}" }} {{ 'DATA' 0l }} {{ 'STR' "0"'''
        assert s.count(key) == 1
        s = s.replace(key, key.replace("0", "1"))
    line = next(x for x in s.splitlines() if "bb-houses" in x)
    assert line.endswith('" } }')
    return s.replace(
        line, line[:-5] + r"\n" + extra.strip().replace("\n", r"\n") + line[-5:]
    )


def save(s):
    (D / "gnome_cuckoo_village/gnome_cuckoo_village.lev").write_text(s)


if __name__ == "__main__":
    # Keep ordinary lighting through frame 94. Set a bit of the actor ID
    # on each of the next nine frames. The draw order stays constant.
    masks = "\n".join(f"789 bb@ {95 + i} = if {2**i} 788 bb! then" for i in range(9))
    save(
        level(f"""
789 bb@ 1 + 789 bb!
0 788 bb!
{masks}
789 bb@ 94 > if
440 10 do
i 13 = if else i 788 bb@ & 0 = if 1 else 0 then INDEXOF_RECEIVE_LOCAL_LIGHT i write-actor-mailbox then
loop
then
77 0 sys 65 0 sys 82 0 sys 75 0 sys 32 0 sys 789 bb@ 1 sys 10 0 sys
""")
    )
