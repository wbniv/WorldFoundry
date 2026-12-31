"""Runtime diagnostics descriptors and real host transactions for process-global settings."""
from oad_fixture import diagnostics_sources
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'wflevels/baseline'))
sys.path.insert(0,str(ROOT/'scripts'))
from runtime_options_inventory import inventory


def test_inventory_and_stable_pair():
    fields=inventory()
    assert len({f['id'] for f in fields})==len(fields)
    source=(ROOT/'wflevels/baseline/settings-gallery.oas').read_text()
    assert source.count('PROPERTY_SHEET_HEADER(Runtime Options,0)')==1
    assert all(field['key'] in source for field in fields)
    assert next(f['key'] for f in fields if f['id']==1000)=='runtime_show_fps'

def test_active_long_parser_switches_accounted_for():
    source=(ROOT/'wfsource/source/game/main.cc').read_text().split('ParseCommandLine(int argc, char** argv)',1)[1].split('void\nPIGSMain',1)[0]
    source=re.sub(r"//[^\n]*", "", source)
    found=set()
    for literal in re.findall(r'"(-[a-z][a-z-]*(?:=)?)',source):
        # Patterns matched against argv+1 retain the second dash.
        found.add(literal if literal.startswith('--') else '-'+literal)
    found.discard("--plant-")  # Explicit rejection of removed options, not a parser capability.
    cli={c for f in inventory() for c in f['cli']}
    cli.update(json.loads((ROOT/'wflevels/baseline/runtime-options.json').read_text())['exclusions'])
    assert found<=cli, found-cli

def test_diagnostics_process_transactions(tmp_path):
    exe=tmp_path/'runtime-options'
    subprocess.run(['c++','-std=c++17','-O1',*diagnostics_sources(tmp_path),'-I'+str(ROOT/'engine'),str(ROOT/'tests/runtime_options_test.cpp'),*[str(ROOT/'engine'/n) for n in ['runtime_properties.cpp','runtime_property_form.cpp','runtime_property_host.cpp']],str(ROOT/'wftools/wf_attr_edit/target/release/libwf_attr_edit.a'),'-ldl','-lpthread','-lm','-o',str(exe)],check=True)
    subprocess.run([exe],check=True)
