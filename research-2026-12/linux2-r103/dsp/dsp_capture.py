#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""dsp_capture.py - DSP capture/analysis for the Z50 camera emulator.

Subcommands:
  run      Boot stock firmware in the emulator with maximal tracing (full MMIO
           trace via Z50_MMIO_QUIET removal, -d guest_errors,unimp -D file,
           optional QEMU gic_* trace events, periodic GDB snapshots of the GIC
           distributor). Scenarios: boot (idle observation), menu (open the
           stock menu after the checkpoint). Raw logs are compressed into the
           capture directory.
  analyze  Classify a capture directory (run output) or any existing trace
           (--trace file.jsonl|devices.log). Writes events.jsonl (DSP-related
           events only) and summary.json into the capture/output directory and
           prints a human summary.

The driver itself must be launched under the coordination wrapper:
  python -I -X utf8 -u C:\tmp\z50-linux2-coord\qemu_slot.py run --owner DX1 \
      --wait-min 60 -- python -I -B -X utf8 -u Z:\proshivka\linux2\dsp\dsp_capture.py run ...

Recipe mirrors boot_health.py (S167): lens-ack + calibration NOR + paired TG +
SD snapshot, checkpoint 0x10035708. Z50_LCD_SCANOUT_TEST is never set.
"""
import argparse
import bisect
import gzip
import json
import os
import re
import struct
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_EMU = Path(r'Z:\proshivka\emulator\emulator')
DEFAULT_FIRMWARE = Path(r'Z:\proshivka\mv10\apps\out\usbw\EG1630WO.BIN')
DEFAULT_SD = DEFAULT_EMU / '.local' / 'sd-lab.img'
DEFAULT_INDEX = Path(r'Z:\proshivka\firewere\firmware\INDEX.csv')
DEFAULT_QEMU = DEFAULT_EMU / '.build' / 'build' / 'qemu-system-arm.exe'
CHECKPOINT = 0x10035708          # boot_health.py:162 recipe
DSP_CLASSES = {'dsp', 'dsp_tcm', 'ipcu', 'crg', 'nikon_power'}

RE_MMIO = re.compile(r'Z50_MMIO ([RW]) 0x([0-9a-f]+) size=(\d+) value=0x([0-9a-f]+) pc=0x([0-9a-f]+)')
RE_UNMODELED = re.compile(r'Z50_LAB_UNMODELED (read|write) addr=0x([0-9a-f]+) size=(\d+) '
                          r'value=0x([0-9a-f]+) pc=0x([0-9a-f]+)')
RE_CAPTURE_W = re.compile(r'Z50_CAPTURE_TRACE W 0x([0-9a-f]+) value=0x([0-9a-f]+) pc=0x([0-9a-f]+)(?: lr=0x([0-9a-f]+))?')
RE_INVALID = re.compile(r'Invalid (?:access|\S+) at addr 0x([0-9a-f]+),? size (\d+).*?region: ?[\'"]?([^\'"\n]*)', re.I)


# ---------------------------------------------------------------- regions ----
class Regions:
    def __init__(self, path):
        self.raw = json.loads(Path(path).read_text(encoding='utf-8'))
        regs = []
        for r in self.raw['regions']:
            regs.append((int(r['base'], 16), int(r['size'], 16), r['name'], r['class'],
                         r.get('confidence', ''), r.get('decode', {}), r.get('provenance', '')))
        regs.sort(key=lambda t: (t[1], t[0]))      # smallest first: most specific wins
        self.regs = regs
        self.irq = self.raw.get('irq_interest', {})
        self.emu = self.raw.get('emulator', {})

    def classify(self, addr):
        for base, size, name, cls, conf, decode, prov in self.regs:
            if base <= addr < base + size:
                return dict(region=name, region_class=cls, confidence=conf,
                            decode=decode, provenance=prov)
        return dict(region=None, region_class='unmapped', confidence='', decode={}, provenance='')

    def intids_for_gicd(self, addr, value=None):
        """INTIDs of interest touched by a GICD register word at addr."""
        base = 0x2C001000
        off = addr - base
        interest = {int(k): v for k, v in self.irq.get('intids', {}).items()}
        hits = []
        zones = (('isenabler', 0x100, 32), ('icenabler', 0x180, 32), ('ispendr', 0x200, 32),
                 ('icpendr', 0x280, 32), ('ipriorityr', 0x400, 256), ('itargetsr', 0x800, 256),
                 ('icfgr', 0xC00, 256))
        for kind, start, span in zones:
            if start <= off < start + span * 4:
                word = (off - start) // 4
                for intid in interest:
                    if intid // (16 if kind == 'icfgr' else 32) == word and (
                            kind in ('itargetsr', 'icfgr') or (value or 0)):
                        hits.append((kind, intid, interest[intid]))
        return hits


# --------------------------------------------------------------- pc lookup ---
class PcMap:
    def __init__(self, csv_path):
        self.ok = False
        self.names = []
        path = Path(csv_path)
        if not path.exists():
            return
        addrs, names = [], []
        with path.open(encoding='utf-8', errors='replace') as fh:
            head = fh.readline()
            if 'addr' not in head:
                return
            for line in fh:
                parts = line.split(',')
                if len(parts) < 12:
                    continue
                try:
                    addrs.append(int(parts[0], 16))
                except ValueError:
                    continue
                names.append((parts[3], parts[10] if len(parts) > 10 else ''))
        pairs = sorted(zip(addrs, names))      # INDEX.csv rows are not address-sorted
        self.addrs = [p[0] for p in pairs]
        self.names = [p[1] for p in pairs]
        self.ok = bool(addrs)

    def lookup(self, pc):
        if not self.ok or not pc:
            return None
        i = bisect.bisect_right(self.addrs, pc) - 1
        if i < 0:
            return None
        base = self.addrs[i]
        name, sig = self.names[i]
        if pc - base > 0x20000:
            return None                     # too far from any known function start
        return dict(func=name, func_addr=hex(base), offset=pc - base, signature=sig)


# ------------------------------------------------------- trace file parsing --
def iter_events_from_lines(lines, fname):
    """Yield raw event dicts from devices.log-style or static-scan JSONL text."""
    fmt = None
    for n, line in enumerate(lines):
        line = line.rstrip('\r\n')
        if not line:
            continue
        if line.startswith('{'):
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if fmt is None:
                fmt = 'static-scan'
            if isinstance(rec.get('addr'), str):
                addr_s = rec['addr'].split(':')[-1]
                try:
                    addr = int(addr_s, 16)
                except ValueError:
                    continue
            else:
                continue
            yield dict(line=n, file=fname, source='static-scan', kind='static_write',
                       addr=addr, rw='W', value=rec.get('value'), size=int(rec.get('size') or 4),
                       pc=int(rec.get('at') or '0', 16), func=int(rec.get('func') or '0', 16))
            continue
        m = RE_MMIO.match(line)
        if m:
            if fmt is None:
                fmt = 'devices.log'
            yield dict(line=n, file=fname, source='devices.log', kind='mmio', rw=m[1],
                       addr=int(m[2], 16), size=int(m[3]), value=int(m[4], 16), pc=int(m[5], 16))
            continue
        m = RE_UNMODELED.match(line)
        if m:
            yield dict(line=n, file=fname, source='devices.log', kind='unmodeled', rw=m[1].upper()[:1],
                       addr=int(m[2], 16), size=int(m[3]), value=int(m[4], 16), pc=int(m[5], 16))
            continue
        m = RE_CAPTURE_W.match(line)
        if m:
            yield dict(line=n, file=fname, source='devices.log', kind='capture_write', rw='W',
                       addr=int(m[1], 16), size=4, value=int(m[2], 16), pc=int(m[3], 16),
                       lr=int(m[4] or '0', 16))
            continue
        m = RE_INVALID.search(line)
        if m and ('Invalid' in line or 'unimplemented' in line.lower()):
            yield dict(line=n, file=fname, source='qemu-debug', kind='qemu_invalid', rw='?',
                       addr=int(m[1], 16), size=int(m[2] or 0), value=0, pc=0, region_qemu=m[3])
    if fmt:
        yield dict(line=-1, file=fname, source='meta', kind='format', fmt=fmt)


def open_log(path):
    p = Path(path)
    if p.suffix == '.gz':
        return gzip.open(p, 'rt', encoding='utf-8', errors='replace')
    return p.open(encoding='utf-8', errors='replace')


# ------------------------------------------------------------ gic snapshots --
GICD, GICC = 0x2C001000, 0x2C002000


def gic_snapshot(remote, regions):
    """Side-effect-free GIC reads over the GDB transport (guest is stopped)."""
    def words(addr, nbytes):
        data = remote.memory(addr, nbytes)
        return [struct.unpack_from('<I', data, i)[0] for i in range(0, len(data), 4)]
    interest = {int(k): v for k, v in regions.irq.get('intids', {}).items()}
    snap = dict(kind='gic_snapshot', wall=time.time(),
                gicd_ctlr=words(GICD, 4)[0],
                isenabler=words(GICD + 0x100, 32),
                ispendr=words(GICD + 0x200, 32),
                itargetsr_224=words(GICD + 0x838, 8),
                icfgr_224=words(GICD + 0xC38, 8),
                gicc_ctlr=words(GICC, 4)[0],
                gicc_pmr=words(GICC + 4, 4)[0])
    snap['interest_enabled'] = {name: bool(snap['isenabler'][i // 32] >> (i % 32) & 1)
                                for i, name in interest.items()}
    snap['interest_pending'] = {name: bool(snap['ispendr'][i // 32] >> (i % 32) & 1)
                                for i, name in interest.items()}
    return snap


# ---------------------------------------------------------------- run -------
class QemuArgPatch:
    """Inject -d unimp/-D and optional -trace into the emulator's own QEMU argv
    inside this process only; shared trees stay byte-identical."""

    def __init__(self, debug_log, gic_trace):
        self.debug_log = str(debug_log)
        self.gic_trace = gic_trace
        self.orig = None
        self.injected = None

    def __enter__(self):
        self.orig = subprocess.Popen
        outer = self

        class Patched(subprocess.Popen):
            def __init__(self, args, *a, **kw):
                args = list(args)
                if args and 'qemu-system' in Path(str(args[0])).name:
                    if '-d' in args:
                        i = args.index('-d')
                        opts = sorted(set(args[i + 1].split(',')) | {'guest_errors', 'unimp'})
                        args[i + 1] = ','.join(opts)
                    else:
                        args += ['-d', 'guest_errors,unimp']
                    args += ['-D', outer.debug_log]
                    if outer.gic_trace:
                        args += ['-trace', 'enable=gic_*']
                    outer.injected = args
                super().__init__(args, *a, **kw)

        subprocess.Popen = Patched
        return self

    def __exit__(self, *exc):
        subprocess.Popen = self.orig
        return False


def qemu_running_names():
    names = []
    for exe in ('qemu-system-arm.exe', 'qemu-system-arm-frame-scene.exe'):
        try:
            r = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq ' + exe, '/NH'],
                               capture_output=True, timeout=30)
            text = r.stdout.decode('mbcs', errors='replace')
            names += [l.split()[0] for l in text.splitlines() if 'qemu-system' in l.lower()]
        except Exception:
            pass
    return names


def new_capture_dir(root, scenario):
    stamp = datetime.now().strftime('%Y%m%d-%H%M')
    d = Path(root) / ('%s-%s' % (stamp, scenario))
    k = 1
    while d.exists():
        d = Path(root) / ('%s-%s-%d' % (stamp, scenario, k))
        k += 1
    d.mkdir(parents=True)
    return d


def gz_copy(src, dst, keep_raw=False):
    src, dst = Path(src), Path(dst)
    if not src.exists():
        return None
    with src.open('rb') as fin, gzip.open(dst, 'wb', compresslevel=6) as fout:
        while True:
            chunk = fin.read(1 << 20)
            if not chunk:
                break
            fout.write(chunk)
    out = dict(raw_bytes=src.stat().st_size, gz_bytes=dst.stat().st_size, gz=str(dst))
    if not keep_raw:
        try:
            src.unlink()
        except OSError:
            out['raw_left'] = True
    return out


def cmd_run(a):
    scratch = Path(a.scratch)
    sessions = scratch / 'sessions'
    sessions.mkdir(parents=True, exist_ok=True)
    capture = new_capture_dir(a.out, a.scenario)
    os.environ['Z50_SESSION_DIR'] = str(sessions)     # local disk: fast, no Z: rewrites
    sys.path.insert(0, str(a.emulator_dir))
    import session_z50                                # noqa: E402  (project emulator modules)
    import boot_health                                # noqa: E402
    import z50_input                                  # noqa: E402

    running = qemu_running_names()
    if running:
        print('REFUSED: another QEMU is running: %s' % running)
        return 3
    for p in (a.emulator_dir, a.firmware, a.sd):
        if not Path(p).exists():
            print('MISSING', p)
            return 2

    device_env = z50_input.camera_status_env()
    device_env['Z50_EXMCU_LENS_ACK'] = '1'
    nor_env, nor_inputs = boot_health.calibration_nor()
    device_env.update(nor_env)
    device_env.update(Z50_TG_PERIODIC_TEST='1', Z50_TG_PAIRED_TEST='1', Z50_ORIENTATION_MODEL='1')
    device_env['Z50_MMIO_QUIET'] = None               # pop => FULL emulator MMIO trace
    report = dict(scope='DSP capture: full MMIO trace + unimp/guest_errors + GIC snapshots; '
                       'stock firmware, emulator has NO DSP model',
                  scenario=a.scenario, seconds_after_checkpoint=a.seconds,
                  started=datetime.now().isoformat(timespec='seconds'),
                  firmware=str(a.firmware), sd=str(a.sd), capture=str(capture),
                  nor_inputs=nor_inputs, samples=[], outcome='started')

    patch = QemuArgPatch(capture / 'qemu-debug.log', a.gic_trace)
    session = None
    gic_events = []
    t0 = time.monotonic()
    try:
        with patch:
            session = session_z50.Session('dsp-' + a.scenario, firmware=a.firmware,
                                          device_env=device_env, sd_image=a.sd)
            report['session_dir'] = str(session.out)
            report['provenance'] = session.provenance
            print('SESSION_DIR', session.out, flush=True)
            session.run_to(CHECKPOINT, seconds=240)
            report['checkpoint_wall_seconds'] = round(time.monotonic() - t0, 1)
            report['checkpoint_reached'] = True
            print('CHECKPOINT after %.1f s' % report['checkpoint_wall_seconds'], flush=True)
            regions = Regions(a.regions)
            gic_events.append(gic_snapshot(session.remote, regions))
            menu_done = False
            deadline = time.monotonic() + a.seconds
            i = 0
            while time.monotonic() < deadline:
                if a.scenario == 'menu' and not menu_done and time.monotonic() - (t0 + report['checkpoint_wall_seconds']) > 30:
                    try:
                        import z50_addresses as zaddr
                        session.input(zaddr.OPEN_MENU, [zaddr.MENU_OBJECT, 1])
                        menu_done = True
                        report['menu_opened'] = True
                        print('MENU opened', flush=True)
                    except Exception as exc:
                        report['menu_error'] = '%s: %s' % (type(exc).__name__, exc)
                        menu_done = True
                session.run_for(min(a.sample, max(0.5, deadline - time.monotonic())))
                state = boot_health.snapshot(session)
                state['elapsed_wall_seconds'] = round(time.monotonic() - t0, 1)
                report['samples'].append(state)
                i += 1
                if i % 2 == 0:
                    gic_events.append(gic_snapshot(session.remote, regions))
                print(json.dumps({k: state.get(k) for k in
                                  ('power', 'pending_mask', 'setup_state', 'elapsed_wall_seconds')}),
                      flush=True)
            report['outcome'] = 'completed'
    except Exception as exc:
        report.update(outcome='emulation_error', error='%s: %s' % (type(exc).__name__, exc))
        print('ERROR', report['error'], flush=True)
    finally:
        if session is not None:
            try:
                session.close()
            except Exception as exc:
                report['close_error'] = '%s: %s' % (type(exc).__name__, exc)
        report['wall_seconds'] = round(time.monotonic() - t0, 1)
        if gic_events:
            with (capture / 'gic_snapshots.jsonl').open('w', encoding='utf-8') as fh:
                for ev in gic_events:
                    fh.write(json.dumps(ev, default=str) + '\n')
            report['gic_snapshots'] = len(gic_events)
        sdir = Path(report.get('session_dir') or '')
        if sdir.exists():
            report['devices_log'] = gz_copy(sdir / 'devices.log', capture / 'devices.log.gz',
                                            keep_raw=a.keep_raw)
            for extra in ('boot.json', 'audit.json'):
                src = sdir / extra
                if src.exists():
                    (capture / ('session-' + extra)).write_bytes(src.read_bytes())
            try:
                for f in sdir.iterdir():
                    if f.is_file() and f.suffix in ('.png', '.ppm'):
                        (capture / f.name).write_bytes(f.read_bytes())
                        break
            except OSError:
                pass
        (capture / 'run-report.json').write_text(json.dumps(report, indent=1, default=str),
                                                 encoding='utf-8')
        print('CAPTURE', capture, 'outcome', report['outcome'], flush=True)
    return 0 if report.get('outcome') == 'completed' else 1


# ---------------------------------------------------------------- analyze ----
def gic_snapshot_events(path, regions):
    out = []
    if not Path(path).exists():
        return out
    with Path(path).open(encoding='utf-8') as fh:
        for n, line in enumerate(fh):
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            rec['line'] = n
            rec['file'] = Path(path).name
            rec['source'] = 'gic_snapshot'
            out.append(rec)
    return out


def cmd_analyze(a):
    regions = Regions(a.regions)
    pcm = PcMap(a.index)
    events, formats, unmodeled, gic_raw = [], set(), [], []
    targets = []
    if a.trace:
        targets = [(a.trace, None)]
    else:
        cdir = Path(a.capturedir)
        if not cdir.exists():
            print('NO DIR', cdir)
            return 2
        targets = [(p, None) for p in
                   sorted(list(cdir.glob('devices.log*')) + list(cdir.glob('qemu-debug.log*')))]
        gic_raw = gic_snapshot_events(cdir / 'gic_snapshots.jsonl', regions)
    for path, _ in targets:
        with open_log(path) as fh:
            for ev in iter_events_from_lines(fh, Path(path).name):
                if ev['kind'] == 'format':
                    formats.add(ev['fmt'])
                    continue
                events.append(ev)
    for ev in gic_raw:
        events.append(dict(kind='gic_snapshot', file=ev.get('file'), line=ev.get('line'),
                           source='gic_snapshot', wall=ev.get('wall'),
                           isenabler=ev.get('isenabler'), ispendr=ev.get('ispendr'),
                           interest_enabled=ev.get('interest_enabled'),
                           interest_pending=ev.get('interest_pending')))
        unmodeled.append(dict(kind='gic_snapshot', wall=ev.get('wall')))

    total_mmio = 0
    per_region, per_class, dsp_events, per_pc = {}, {}, [], {}
    invalid = []
    for ev in events:
        if ev['kind'] in ('gic_snapshot',):
            dsp_events.append(ev)
            continue
        if ev['kind'] == 'qemu_invalid':
            invalid.append(ev)
            cls = regions.classify(ev['addr'])['region_class']
            per_class[cls] = per_class.get(cls, 0) + 1
            continue
        info = regions.classify(ev['addr'])
        cls = info['region_class']
        total_mmio += 1
        per_class[cls] = per_class.get(cls, 0) + 1
        key = info['region'] or ('unmapped:' + hex(ev['addr'] & ~0xfffff))
        per_region[key] = per_region.get(key, 0) + 1
        named = pcm.lookup(ev.get('pc', 0)) if ev.get('pc') else None
        ev['pc_name'] = named['func'] + '+%x' % named['offset'] if named else None
        ev['func_addr'] = named['func_addr'] if named else None
        ev['signature'] = named['signature'] if named else None
        rel = False
        if cls in DSP_CLASSES:
            rel = True
        elif cls in ('gicd', 'gicc'):
            hits = regions.intids_for_gicd(ev['addr'], ev.get('value'))
            ev['irq_hits'] = hits
            rel = bool(hits)
        if rel:
            dsp_events.append(ev)
            if ev.get('pc') and ev.get('pc_name'):
                per_pc.setdefault(ev['pc_name'], 0)
                per_pc[ev['pc_name']] += 1
        if ev['kind'] == 'unmodeled':
            unmodeled.append(dict(addr=hex(ev['addr']), rw=ev['rw'], pc=hex(ev.get('pc', 0)),
                                  pc_name=ev.get('pc_name'), value=hex(ev.get('value', 0))))

    # IRQ state from snapshots
    irq_final, irq_enabled_any, interest_final, irq_changes = set(), set(), {}, []
    prev_enabled = None
    for ev in events:
        if ev['kind'] != 'gic_snapshot':
            continue
        en = ev.get('isenabler') or []
        bits = set()
        for wi, word in enumerate(en):
            for b in range(32):
                if (word >> b) & 1:
                    bits.add(wi * 32 + b)
        irq_final = bits
        if prev_enabled is not None and bits != prev_enabled:
            irq_changes.append(dict(new=sorted(bits - prev_enabled), gone=sorted(prev_enabled - bits)))
        prev_enabled = bits
        for name, on in (ev.get('interest_enabled') or {}).items():
            if on:
                irq_enabled_any.add(name)
        interest_final = ev.get('interest_enabled') or interest_final
    boot = {}
    rp = None
    if not a.trace:
        rp = Path(a.capturedir) / 'run-report.json'
        if rp.exists():
            r = json.loads(rp.read_text(encoding='utf-8'))
            boot = dict(scenario=r.get('scenario'), outcome=r.get('outcome'),
                        wall_seconds=r.get('wall_seconds'),
                        checkpoint_reached=r.get('checkpoint_reached'),
                        checkpoint_wall_seconds=r.get('checkpoint_wall_seconds'),
                        firmware=r.get('firmware'),
                        provenance=(r.get('provenance') or {}).get('firmware_sha256'),
                        device_options=sorted((r.get('provenance') or {}).get('device_options', {})),
                        samples=len(r.get('samples') or []),
                        power_states=sorted({s.get('power') for s in (r.get('samples') or [])},
                                            key=str),
                        final_state=r.get('samples')[-1] if r.get('samples') else None)
    summary = dict(
        generated=datetime.now().isoformat(timespec='seconds'),
        input=dict(capturedir=str(a.capturedir) if not a.trace else None,
                   trace=str(a.trace) if a.trace else None, formats=sorted(formats)),
        total_mmio_events=total_mmio,
        per_class=dict(sorted(per_class.items())),
        per_region=dict(sorted(per_region.items())),
        dsp_related_events=len(dsp_events),
        unmodeled_accesses=unmodeled,
        qemu_invalid_events=[dict(addr=hex(i['addr']), region=i.get('region_qemu'), line=i['line'])
                             for i in invalid][:200],
        irq=dict(final_enabled_intids=sorted(irq_final),
                 interest_enabled_ever=sorted(irq_enabled_any),
                 interest_final=interest_final, changes=irq_changes),
        dsp_pc_top=[dict(pc=k, events=v) for k, v in
                    sorted(per_pc.items(), key=lambda kv: -kv[1])[:25]],
        boot=boot,
        limits=dict(emulator_dsp_model=None,
                    note='The emulator has no DSP model: accesses to DSP windows would stop the '
                         'guest (Z50_LAB_UNMODELED); absence of such lines plus zero DSP-window '
                         'MMIO events is evidence of no access on the traced paths only.')
    )
    outdir = Path(a.capturedir) if not a.trace else Path(a.outdir or (a.capturedir or '.'))
    outdir.mkdir(parents=True, exist_ok=True)
    with (outdir / 'events.jsonl').open('w', encoding='utf-8') as fh:
        for ev in dsp_events:
            fh.write(json.dumps(ev, default=str) + '\n')
    (outdir / 'summary.json').write_text(json.dumps(summary, indent=1), encoding='utf-8')

    print('=== DSP capture analyze ===')
    print('input formats      :', ', '.join(sorted(formats)) or '(none parsed)')
    print('total MMIO events  :', total_mmio)
    print('per class          :', json.dumps(dict(sorted(per_class.items()))))
    print('DSP-related events :', len(dsp_events), '-> ', outdir / 'events.jsonl')
    print('unmodeled accesses :', len([u for u in unmodeled if u.get('addr')]),
          json.dumps([u for u in unmodeled if u.get('addr')][:20], ensure_ascii=False))
    print('qemu invalid       :', len(invalid))
    print('IRQ enabled final  :', sorted(irq_final)[:64], '...' if len(irq_final) > 64 else '')
    print('DSP/TL4 IRQs ever enabled:', sorted(irq_enabled_any) or 'NONE')
    print('DSP/TL4 interest final    :', json.dumps(interest_final))
    if boot:
        print('boot:', json.dumps({k: boot.get(k) for k in
                                   ('scenario', 'outcome', 'wall_seconds', 'checkpoint_reached',
                                    'power_states', 'samples')}, ensure_ascii=False))
    for name, cnt in sorted(per_region.items(), key=lambda kv: -kv[1])[:12]:
        print('  region %-28s %d' % (name, cnt))
    return 0


# ---------------------------------------------------------------- main ------
def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)

    r = sub.add_parser('run', help='boot stock firmware with maximal tracing')
    r.add_argument('--scenario', choices=['boot', 'menu'], default='boot')
    r.add_argument('--seconds', type=float, default=120,
                   help='wall seconds of observation after the checkpoint')
    r.add_argument('--sample', type=float, default=5)
    r.add_argument('--emulator-dir', type=Path, default=DEFAULT_EMU)
    r.add_argument('--firmware', type=Path, default=DEFAULT_FIRMWARE)
    r.add_argument('--sd', type=Path, default=DEFAULT_SD)
    r.add_argument('--out', type=Path, default=HERE / 'captures')
    r.add_argument('--scratch', type=Path, default=Path(r'C:\tmp\z50-linux2-work\DX1'))
    r.add_argument('--regions', type=Path, default=HERE / 'dsp_regions.json')
    r.add_argument('--no-gic-trace', dest='gic_trace', action='store_false',
                   help='do not add -trace enable=gic_*')
    r.add_argument('--keep-raw', action='store_true', help='keep uncompressed raw logs in scratch')
    r.set_defaults(fn=cmd_run)

    an = sub.add_parser('analyze', help='classify a capture dir or an existing trace')
    an.add_argument('capturedir', nargs='?', default=None)
    an.add_argument('--trace', type=Path, default=None,
                    help='classify a single existing trace file instead (devices.log[.gz], '
                         'mmio_flow.jsonl-style static scan, Z50_CAPTURE_TRACE log)')
    an.add_argument('--outdir', type=Path, default=None, help='output dir for --trace mode')
    an.add_argument('--regions', type=Path, default=HERE / 'dsp_regions.json')
    an.add_argument('--index', type=Path, default=DEFAULT_INDEX)
    an.set_defaults(fn=cmd_analyze)

    a = ap.parse_args()
    if a.cmd == 'analyze' and not a.trace and not a.capturedir:
        ap.error('analyze needs a capture dir or --trace FILE')
    return a.fn(a)


if __name__ == '__main__':
    raise SystemExit(main())
