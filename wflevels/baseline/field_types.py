"""The baseline actor stores 21 of the 28 touch examples.

The remaining seven exercise form controls in the test harnesses.

Example numbers identify coverage rows. Actor field IDs come from the compiled OAD.

Plan: docs/plans/2026-10-31-baseline-settings-cleanup.md.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXAMPLES_PATH = ROOT / 'docs/plans/2026-10-29-touch-settings-examples.json'
EXAMPLES = {case['id']: case for case in json.loads(EXAMPLES_PATH.read_text())}

OWNER = 'FieldTypes'
TITLE = 'Field types'
SCHEMA = 'FieldTypes'
POSITION = (2, -4, 1)
FIXED = 65536

SECTIONS = ['Numbers', 'Choices', 'Switches', 'Text', 'References', 'Actions']

# One row per example id, in form order: (field id, example id, section, descriptor).
# Descriptor keys: t (OAS type), show (SHOW_AS name), lo/hi (range), choices, pick
# (which choice the sample shows), group, help, readonly, rule, filter, length,
# steps ((stepUp, stepDown) for a SLIDER).
ROWS = [
    (1, 'int-number', 'Numbers', dict(t='INT32', show='NUMBER', lo=0, hi=86400)),
    (2, 'int-slider', 'Numbers', dict(t='INT32', show='SLIDER', lo=0)),
    (3, 'int-color', 'Numbers', dict(t='INT32', show='COLOR', lo=0, hi=0xFFFFFF)),
    (4, 'int-mailbox', 'Numbers', dict(t='INT32', show='MAILBOX', lo=0, hi=159)),
    (5, 'int-default', 'Numbers', dict(t='INT32', show='N_A', lo=0, hi=99)),
    (6, 'float-number', 'Numbers', dict(t='FIXED32', show='NUMBER', lo=0, hi=240)),
    (7, 'float-slider', 'Numbers', dict(t='FIXED32', show='SLIDER', lo=0, hi=1)),
    (22, 'int-readonly', 'Numbers', dict(t='INT32', show='NUMBER', lo=0, hi=99, readonly=True)),
    (25, 'int-help', 'Numbers', dict(t='INT32', show='NUMBER', lo=0, hi=100,
                                     help='How bright the lights are; 0 is off.')),
    # Slider steps (docs/plans/2026-12-03-slider-up-down-steps.md): Right +5, Left -2 on the TV.
    (28, 'int-slider-stepped', 'Numbers', dict(t='INT32', show='SLIDER', lo=0, hi=100, steps=(5, 2))),
    (8, 'enum-default', 'Choices', dict(t='INT32', show='N_A', choices=['Calm', 'Lively', 'Stormy'])),
    (9, 'enum-number', 'Choices', dict(t='INT32', show='NUMBER', choices=['None', 'Speed', 'Flying', 'Shield'])),
    (10, 'enum-dropdown', 'Choices', dict(t='INT32', show='DROPMENU', choices=['Freshwater', 'Saltwater'])),
    (11, 'enum-radio', 'Choices', dict(t='INT32', show='RADIOBUTTONS', pick=0)),
    (12, 'enum-slider', 'Choices', dict(t='INT32', show='SLIDER', pick=1)),
    (13, 'enum-toggle', 'Choices', dict(t='INT32', show='TOGGLE', pick=0)),
    (14, 'enum-combo', 'Choices', dict(t='INT32', show='COMBOBOX', choices=['Staff', 'Sword', 'Bow'])),
    (23, 'enum-many', 'Choices', dict(t='INT32', show='RADIOBUTTONS',
                                      choices=['Choice %d' % i for i in range(1, 13)], pick=3)),
    (24, 'enum-long', 'Choices', dict(t='INT32', show='DROPMENU', choices=[
        'Along the northern wall, facing the glass',
        'In the middle of the tank, under the light',
        'Beside the filter intake, behind the rocks'])),
    (15, 'bool-checkbox', 'Switches', dict(t='INT32', show='CHECKBOX', lo=0, hi=1)),
    (16, 'bool-toggle', 'Switches', dict(t='INT32', show='TOGGLE', lo=0, hi=1)),
    (17, 'str-plain', 'Text', dict(t='STRING', show='N_A', length=32)),
    (18, 'str-uint32', 'Text', dict(t='STRING', show='NUMBER', length=11, rule='uint32-decimal')),
    (19, 'str-multiline', 'Text', dict(t='XDATA', show='TEXTEDITOR', multiline=True)),
    (20, 'str-filename', 'Text', dict(t='STRING', show='FILENAME', length=32, filter='*.png')),
    (21, 'ref-readonly', 'References', dict(t='OBJECT_REFERENCE', show='N_A', readonly=True)),
    # Form-only examples (kind 9, and "spacer" is kind 10).
    (26, 'action', 'Actions', dict(action='action')),
    (27, 'spacer', 'Actions', dict(action='spacer')),
]

GAPS = [
    'The four text examples, reference, action and spacer are form-only test rows.',
]


def split_sample(case):
    """"Label · value" -> (label, value). Actions and spacers have no value."""
    label, _, value = case['sample'].partition(' · ')
    return label, value


def _number(text):
    return text.split()[0]


def rows():
    """Each row resolved against the JSON: label, group, value and descriptor fields."""
    out = []
    for field_id, example, section, d in ROWS:
        case = EXAMPLES[example]
        label, sample = split_sample(case)
        row = dict(id=field_id, key=example, section=section, case=case, group=None, help=d.get('help', ''),
                   readonly=d.get('readonly', False), rule=d.get('rule'), multiline=d.get('multiline', False),
                   steps=d.get('steps'))
        if 'action' in d:
            row.update(kind='action', action=d['action'], label='' if d['action'] == 'spacer' else case['sample'])
            out.append(row)
            continue
        if ' / ' in label:  # "Lighting / Intensity": a group heading, then the field.
            row['group'], label = label.split(' / ', 1)
        row.update(label=label, type=d['t'], show=d['show'])
        if 'choices' in d or 'pick' in d:
            choices = d.get('choices') or sample.split(' / ')
            if 'pick' in d:
                pick = d['pick']
            elif sample.endswith('…'):
                pick = next(i for i, c in enumerate(choices) if c.startswith(sample[:-1]))
            elif sample[:1].isdigit():  # "2 (Flying)": the numeric id, then its label.
                pick = int(_number(sample))
                assert choices[pick] == sample.split('(', 1)[1].rstrip(')'), example
            else:
                pick = choices.index(sample)
            row.update(kind='Enum', lo=0, hi=len(choices) - 1, default=pick, choices=choices,
                       initial=str(pick), display=choices[pick])
        elif d['t'] == 'INT32':
            if d['show'] == 'COLOR':
                value = int(sample.lstrip('#'), 16)
            elif d['show'] == 'CHECKBOX' or d['show'] == 'TOGGLE':
                value = {'On': 1, 'Off': 0}[sample]
            else:
                value = int(_number(sample))
            hi = d['hi'] if 'hi' in d else int(sample.split(' / ')[1])  # "65 / 100"
            # CHECKBOX and TOGGLE integers without choices compile to Bool (wf_attr_schema).
            kind = 'Bool' if d['show'] in ('CHECKBOX', 'TOGGLE') else 'Int'
            row.update(kind=kind, lo=d['lo'], hi=hi, default=value, initial=str(value), display=sample)
        elif d['t'] == 'FIXED32':
            value = _number(sample)
            row.update(kind='Float', lo=d['lo'] * FIXED, hi=d['hi'] * FIXED, default=round(float(value) * FIXED),
                       initial=value, display=sample)
        elif d['t'] == 'XDATA':
            first = sample.rstrip('…')  # The sample shows the first line, cut short.
            row.update(kind='Annotation', initial=first + '\nSecond line', display=sample)
        elif d['t'] == 'STRING':
            row.update(kind='Str', length=d['length'], initial=sample, display=sample, filter=d.get('filter'))
        elif d['t'] == 'OBJECT_REFERENCE':
            row.update(kind='ObjRef', initial=sample, display=sample)
        else:
            raise ValueError('No descriptor spelling for ' + example)
        out.append(row)
    return out


def actor_oas(types, shows):
    """Actor schema for scalar examples; bounded text awaits OAD overlay support."""
    lines = ['@* Generated from field_types.py; do not hand-edit.',
             'TYPEHEADER(Field Types,FieldTypes)', '    @include settings.inc']
    resolved = rows()
    for section in ('Numbers', 'Choices', 'Switches'):
        lines.append('PROPERTY_SHEET_HEADER(%s,%d)' % (section, 1 if section == 'Numbers' else 0))
        group = None
        for row in resolved:
            if row['section'] != section or row['kind'] not in ('Int', 'Float', 'Enum', 'Bool'):
                continue
            if row['group'] != group:
                if group is not None: lines.append('GROUP_STOP()')
                group = row['group']
                if group is not None: lines.append('GROUP_START(' + group + ')')
            show = 'SHOW_AS_' + row['show'] + ('' if row['readonly'] else '|SHOW_AS_LIVE')
            label = row['label'].replace(',', ';')
            help_text = row['help'].replace(',', ';')
            if row['type'] == 'FIXED32':
                entry = 'TYPEENTRYFIXED32(%s,%s,%s,%s,%s,%s,"%s")' % (
                    row['key'], label, row['lo'], row['hi'], row['default'], show, help_text)
            else:
                choices = '|'.join(row.get('choices') or []).replace(',', ';')
                entry = 'TYPEENTRYINT32(%s,%s,%s,%s,%s,"%s",%s,"%s")' % (
                    row['key'], label, row['lo'], row['hi'], row['default'], choices, show, help_text)
            if row.get('steps'):
                entry = entry[:-1] + ',stepUp=>%d,stepDown=>%d)' % row['steps']
            lines.append(entry)
        if group is not None: lines.append('GROUP_STOP()')
        lines.append('PROPERTY_SHEET_FOOTER')
    # The settings every level offers (oas/global_settings.inc), last so no field id above moves.
    lines.append('\t@include global_settings.inc')
    lines.append('TYPEFOOTER')
    return '\n'.join(lines) + '\n'
