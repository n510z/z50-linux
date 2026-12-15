#!/usr/bin/env python
# -*- coding: utf-8 -*-
r"""watch_dsp_irq.py - locate the stock firmware code that enables DSP IRQ lines.

Boot exactly like dsp_capture.py run (S167 recipe), reach checkpoint 0x10035708,
then arm a GDB hardware write-watchpoint on GICD_ISENABLER7 (0x2c00111c, INTIDs
224-255) and resume. Every stop is recorded: PC, LR, r0-r3, plus the new value
of the watched word. PCs are resolved through INDEX.csv.

Run under the coordination wrapper:
  python -I -X utf8 -u qemu_slot.py run --owner DX1 --wait-min 60 -- \
      python -I -B -X utf8 -u Z:\proshivka\linux2\dsp\watch_dsp_irq.py
"""
import json
import os
import struct
import sys
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRATCH = Path(r'C:\tmp\z50-linux2-work\DX1')
EMU = Path(r'Z:\proshivka\emulator\emulator')
FW = Path(r'Z:\proshivka\mv10\apps\out\usbw\EG1630WO.BIN')
SD = EMU / '.local' / 'sd-lab.img'
CHECKPOINT = 0x10035708
WATCH_ADDR = 0x2C00111C          # GICD_ISENABLER7: INTIDs 224-255 (DSP_0/1/2=227-229, TL4_0/1=247-248)
MAX_STOPS = 14
STOP_TIMEOUT = 90

sys.path.insert(0, str(HERE))
sys.path.insert(0, str(EMU))
os.environ['Z50_SESSION_DIR'] = str(SCRATCH / 'sessions')


def qemu_running_names():
    import subprocess as sp
    names = []
    for exe in ('qemu-system-arm.exe', 'qemu-system-arm-frame-scene.exe'):
        try:
            r = sp.run(['tasklist', '/FI', 'IMAGENAME eq ' + exe, '/NH'],
                       capture_output=True, timeout=30)
            names += [l.split()[0] for l in r.stdout.decode('mbcs', errors='replace').splitlines()
                      if 'qemu-system' in l.lower()]
        except Exception:
            pass
    return names


def main():
    from dsp_capture import QemuArgPatch, PcMap, Regions, new_capture_dir
    if qemu_running_names():
        print('REFUSED: another QEMU is running')
        return 3
    pcm = PcMap(Path(r'Z:\proshivka\firewere\firmware\INDEX.csv'))
    regions = Regions(HERE / 'dsp_regions.json')
    capture = new_capture_dir(HERE / 'captures', 'watch-dsp-irq')
    report = dict(scope='write-watchpoint on GICD_ISENABLER7 to find the DSP-IRQ enabler PC',
                  watch_addr=hex(WATCH_ADDR), started=datetime.now().isoformat(timespec='seconds'),
                  stops=[], outcome='started')
    import session_z50
    import boot_health
    import z50_input

    device_env = z50_input.camera_status_env()
    device_env['Z50_EXMCU_LENS_ACK'] = '1'
    nor_env, nor_inputs = boot_health.calibration_nor()
    device_env.update(nor_env)
    device_env.update(Z50_TG_PERIODIC_TEST='1', Z50_TG_PAIRED_TEST='1', Z50_ORIENTATION_MODEL='1')
    # Z50_MMIO_QUIET stays: the watchpoint run needs IRQ-writer PCs, not the MMIO trace.

    session = None
    t0 = time.monotonic()
    try:
        with QemuArgPatch(capture / 'qemu-debug.log', False):
            session = session_z50.Session('dsp-watch', firmware=FW, device_env=device_env,
                                          sd_image=SD)
            report['session_dir'] = str(session.out)
            report['provenance'] = session.provenance
            print('SESSION_DIR', session.out, flush=True)
            session.run_to(CHECKPOINT, seconds=240)
            print('CHECKPOINT %.1f s' % (time.monotonic() - t0), flush=True)
            r = session.remote
            before = struct.unpack('<I', r.memory(WATCH_ADDR, 4))[0]
            report['word_before_resume'] = '0x%08x' % before
            reply = r.command('Z2,%x,1' % WATCH_ADDR)          # write watchpoint, 4 bytes
            report['watchpoint_armed'] = reply
            print('Z2 reply', reply, flush=True)
            for n in range(MAX_STOPS):
                r.send('c')
                r.sock.settimeout(STOP_TIMEOUT)
                try:
                    packet = r.receive()
                except Exception:
                    print('resume window ended (timeout)', flush=True)
                    break
                if not packet.startswith('T'):
                    report['unexpected_packet'] = packet
                    break
                regs = r.registers()
                word = struct.unpack('<I', r.memory(WATCH_ADDR, 4))[0]
                pc = int(regs['r15'], 16)
                lr = int(regs['r14'], 16)
                stop = dict(n=n, packet=packet[:64], pc=hex(pc), lr=hex(lr),
                            word_now='0x%08x' % word,
                            r0=regs.get('r0'), r1=regs.get('r1'), r2=regs.get('r2'),
                            r3=regs.get('r3'),
                            pc_map=pcm.lookup(pc), lr_map=pcm.lookup(lr))
                report['stops'].append(stop)
                print(json.dumps(stop, default=str), flush=True)
                if n == 0:
                    report['first_change'] = '0x%08x -> 0x%08x' % (before, word)
            try:
                r.command('z2,%x,1' % WATCH_ADDR)
            except Exception:
                pass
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
        (capture / 'watch-report.json').write_text(json.dumps(report, indent=1, default=str),
                                                   encoding='utf-8')
        sdir = Path(report.get('session_dir') or '')
        if sdir.exists():
            for extra in ('boot.json', 'audit.json'):
                if (sdir / extra).exists():
                    (capture / ('session-' + extra)).write_bytes((sdir / extra).read_bytes())
        print('CAPTURE', capture, 'outcome', report['outcome'], flush=True)
    return 0 if report.get('outcome') == 'completed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
