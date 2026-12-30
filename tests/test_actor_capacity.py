"""Actor lists and arrays are bounded by their own size and by 16-bit actor indices, in every build."""
from pathlib import Path
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]

# Small adapters, so the production headers compile without the engine around them.
STUBS = {
    'pigsys/pigsys.hp': '''#pragma once
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <new>
using int16 = int16_t; using int32 = int32_t;
#define INLINE inline
#define DBSTREAM1(x)
#define SW_DBSTREAM 0
#define COMMA ,
#define ValidPtr(p) ((p) != nullptr)
#if DO_ASSERTIONS
#define assert(x) ((x) ? (void)0 : (fprintf(stderr, "assert %s\\n", #x), exit(3)))
#define ASSERTIONS(x) x
#else
#define assert(x) ((void)0)
#define ASSERTIONS(x)
#endif
#define AssertMsg(x, m) assert(x)
#define RangeCheck(lo, v, hi) { assert((v) >= (lo)); assert((v) < (hi)); }
#define RangeCheckInclusive(lo, v, hi) { assert((v) >= (lo)); assert((v) <= (hi)); }
#define RangeCheckExclusive(lo, v, hi) { assert((v) > (lo)); assert((v) < (hi)); }
''',
    'memory/memory.hp': '''#pragma once
#include <pigsys/pigsys.hp>
struct Memory {
 void* Allocate(size_t n ASSERTIONS(COMMA const char* = "" COMMA int = 0)) { return malloc(n); }
 void Free(const void* p) { free(const_cast<void*>(p)); }
 void Validate() const {}
};
inline void* operator new[](size_t n, Memory& m) { return m.Allocate(n); }
''',
    'hal/hal.h': '''#pragma once
#include <memory/memory.hp>
extern Memory testMemory;
#define HALLmalloc testMemory
inline void FatalError(const char* s) { fprintf(stderr, "Fatal Error: %s", s); exit(1); }
''',
}


@pytest.fixture(scope='module', params=[1, 0], ids=['assertions', 'release'])
def binary(request, tmp_path_factory):
    tmp = tmp_path_factory.mktemp('capacity')
    for name, text in STUBS.items():
        (tmp/name).parent.mkdir(parents=True, exist_ok=True)
        (tmp/name).write_text(text)
    out = tmp/'actor_capacity'
    subprocess.run(['c++', '-std=c++17', f'-DDO_ASSERTIONS={request.param}', '-DDO_VALIDATION=1', '-I'+str(tmp),
                    '-I'+str(ROOT/'wfsource/source'), str(ROOT/'tests/actor_capacity_test.cc'), '-o', str(out)], check=True)
    return out


@pytest.mark.parametrize('case', [
    'list', 'array',
    'level:2:0', 'level:32768:0', 'level:32000:768', 'level:1:32767',
    'range:0:15', 'range:14:15',
])
def test_within_the_limits(binary, case):
    result = subprocess.run([str(binary), case], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize('case, message', [
    ('list-full', 'actor list is full: 3 entries'),
    ('list-high', 'actor index 32768'),
    ('list-zero', 'actor index 0'),
    ('level:32769:0', 'highest actor index would be 32768'),
    ('level:32000:769', 'highest actor index would be 32768'),
    ('level:2147483647:2147483647', 'highest actor index would be'),
    ('level:0:0', '0 objects'),
    ('level:10:-1', '-1 temporary'),
    ('range:15:15', 'room 2: object is 15, outside 0 to 14'),
    ('range:-1:15', 'room 2: object is -1, outside 0 to 14'),
])
def test_past_a_limit_stops_with_its_name(binary, case, message):
    result = subprocess.run([str(binary), case], capture_output=True, text=True)
    assert result.returncode == 1 and message in result.stderr, (result.returncode, result.stderr)
