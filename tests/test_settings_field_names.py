"""A settings row must not share its name with another field of the same object.

The level compiler and the registry look a field up by its name. The tourbillon's first row called Distance was filled with
every actor's own Distance, 8000 in fixed point, and the settings form showed 524288000. A row that wants such a word gives
it as its display name: TYPEENTRYINT32(Lamp distance,Distance,...).
"""
import collections
from pathlib import Path

import pytest

OAS = Path(__file__).resolve().parents[1] / "wfsource/source/oas"
VALUES = range(8)                           # numbers, text and references (oad.h); sheets and blocks hold no value
HEADER, RECORD = 80, 1491


def fields(path):
    data = path.read_bytes()
    assert (len(data) - HEADER) % RECORD == 0
    for at in range(HEADER, len(data), RECORD):
        name = data[at + 1:at + RECORD].split(b"\0")[0].decode("latin1")
        if name and data[at] in VALUES:
            yield name


@pytest.mark.parametrize("schema", sorted(p.name for p in OAS.glob("*settings.oad")))
def test_every_field_name_is_used_once(schema):
    names = list(fields(OAS / schema))
    assert len(names) > 20
    assert [name for name, n in collections.Counter(names).items() if n > 1] == []
