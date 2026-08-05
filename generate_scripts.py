#!/usr/bin/env python3
"""Generate Eclipse Orchestrator scripts for totality durations 0m30s .. 5m0s.

Output goes to the scripts/ folder next to this file; the folder is created if
missing. This script itself stays in the repo root.

One script per second. Everything outside totality (partials, filter
prompts, diamond rings, Baily's beads, prominences) is C2/C3-relative and
therefore identical in every file; only the number of corona bracket cycles
changes.

Edge sequence, each stage starting 0.5s after the previous one's last frame:
  C2: diamond ring .. C2-4.0 | beads C2-3.5 .. C2+2.0 | prominences C2+2.5 .. C2+4.0
  C3: prominences C3-4.0 .. C3-2.5 | beads C3-2.0 .. C3+3.5 | diamond ring C3+4.0 ..

Bracket geometry:
  - one cycle = 11 frames, 8.2s of triggers + 2.0s closing exposure
  - 2.3s recovery before the next cycle => 10.5s cycle period
  - first frame at C2+5.0s (1.0s after the C2 prominences burst ends at C2+4.0s)
  - cycles are packed from the front; all leftover slack sits before the
    C3 prominences burst at C3-4.0s, protecting it if totality runs short

Re-run after editing the ramp below to rebuild every script.
"""

from pathlib import Path

OUT_DIR = Path(__file__).parent / "scripts"
CAMERA = "Nikon Z6"

MIN_TOTALITY = 30       # seconds
MAX_TOTALITY = 300
STEP = 1                # one script per second of totality duration

FIRST_FRAME = 5.0       # first bracket frame, seconds after C2 (prominences end C2+4.0)
PROM_C3 = 4.0           # C3 prominences burst starts this long before C3
# Minimum gap between the end of a cycle's closing 2s exposure and the C3
# prominences burst, so the buffer can flush before those frames fire. A cycle
# that would not clear this is dropped, and its time becomes extra end margin.
GUARD = 1.7
RECOVERY = 2.3          # delay from the 2s exposure to the next cycle's first frame

# (delay before frame, shutter, exposure seconds, mirror-lockup flag, comment label)
RAMP = [
    (None,  "1/400", 0.0025, "N", "0.1 Rs"),   # delay is FIRST_FRAME or RECOVERY
    (0.6,   "1/200", 0.005,  "Y", "0.2 Rs"),
    (0.6,   "1/100", 0.01,   "Y", "0.5 Rs"),
    (0.6,   "1/50",  0.02,   "Y", "1.0 Rs"),
    (0.7,   "1/25",  0.04,   "Y", "2.0 Rs"),
    (0.7,   "1/13",  0.077,  "Y", "4.0 Rs"),
    (0.8,   "1/6",   0.167,  "Y", "8.0 Rs"),
    (0.8,   "1/3",   0.333,  "Y", "8.0 Rs"),
    (0.8,   "1/1.6", 0.625,  "Y", "8.0 Rs"),
    (1.0,   "1.3",   1.3,    "Y", "8.0 Rs"),
    (1.6,   "2",     2.0,    "Y", "8.0 Rs"),
]
TRIGGER_SPAN = sum(d for d, *_ in RAMP[1:])   # 8.2s, first to last trigger
LAST_EXPOSURE = RAMP[-1][2]                   # the closing 2s frame
# LAST offsets are measured trigger-to-trigger, so RECOVERY runs from the start
# of the closing exposure: 2.3s leaves it 0.3s of slack, the same margin the
# 1.6s delay gives the 1.3s frame ahead of it.
CYCLE = TRIGGER_SPAN + RECOVERY

PREAMBLE = """PLAY,C2,-,00:05:00.0,Sounds/5minutes.wav,,,,,,,,"5 minutes" voice prompt
PLAY,C2,-,00:02:00.0,Sounds/2minutes.wav,,,,,,,,"2 minutes" voice prompt
PLAY,C2,-,00:01:00.0,Sounds/60seconds.wav,,,,,,,,"60 seconds" voice prompt
PLAY,C2,-,00:00:35.0,Sounds/filters_off.wav,,,,,,,,"Filters off" voice prompt
PLAY,C3,+,00:00:35.0,Sounds/filters_on.wav,,,,,,,,"Filters on" voice prompt

## PARTIAL #####################

# Partial 1 (40s before C2)
FOR,(INTERVALOMETER),0,15.000,615
TAKEPIC,C2,-,00:00:40.0,{cam},1/800,5.6,100,0.000,RAW+F-JPG,,N,Partials C1-C2, filter on
ENDFOR

# Partial 2 (40s after C3)
FOR,(INTERVALOMETER),1,15.000,619
TAKEPIC,C3,+,00:00:40.0,{cam},1/800,5.6,100,0.000,RAW+F-JPG,,N,Partials C3-C4, filter on
ENDFOR

## DIAMOND RING #####################

# C2 Diamond Ring (30.5s before C2 until 4s before C2,
# i.e. 0.5s before the C2 Baily's Beads burst starts)
TAKEPIC,C2,-,00:00:30.5,{cam},1/200,5.6,100,0.000,RAW+F-JPG,,N,Diamond Ring C2
RELEASE,C2,-,00:00:30.0,{cam},26,,,,,,,1000

# C3 Diamond Ring (4s after C3 until 34.5s after C3,
# i.e. 0.5s after the C3 Baily's Beads burst ends)
TAKEPIC,C3,+,00:00:04.0,{cam},1/200,5.6,100,0.000,RAW+F-JPG,,N,Diamond Ring C3
RELEASE,C3,+,00:00:04.5,{cam},30,,,,,,,5000

## BAILY'S BEADS #####################

# C2 Baily's Beads (3.5s before C2 until 2s after C2)
TAKEPIC,C2,-,00:00:03.5,{cam},1/4000,5.6,100,0.000,RAW+F-JPG,,N,Baily's Beads C2
RELEASE,C2,-,00:00:03.0,{cam},5,,,,,,,1000

# C3 Baily's Beads (2s before C3 until 3.5s after C3 - the mirror of C2)
TAKEPIC,C3,-,00:00:02.0,{cam},1/4000,5.6,100,0.000,RAW+F-JPG,,N,Baily's Beads C3
RELEASE,C3,-,00:00:01.5,{cam},5,,,,,,,1000

## PROMINENCES #####################

# C2 Prominences (2.5s after C2 until 4s after C2,
# i.e. 0.5s after the C2 Baily's Beads burst ends)
TAKEPIC,C2,+,00:00:02.5,{cam},1/2000,5.6,100,0.000,RAW+F-JPG,,N,Prominences C2
RELEASE,C2,+,00:00:03.0,{cam},1,,,,,,,1000

# C3 Prominences (4s before C3 until 2.5s before C3,
# i.e. 0.5s before the C3 Baily's Beads burst starts)
TAKEPIC,C3,-,00:00:04.0,{cam},1/2000,5.6,100,0.000,RAW+F-JPG,,N,Prominences C3
RELEASE,C3,-,00:00:03.5,{cam},1,,,,,,,1000
""".format(cam=CAMERA)


def label(total_seconds):
    """105 -> '1m45s', 300 -> '5m0s', 30 -> '0m30s'."""
    return f"{total_seconds // 60}m{total_seconds % 60}s"


def offset(seconds):
    """4.0 -> '00:00:04.0', 2.3 -> '00:00:02.3'."""
    m, s = divmod(seconds, 60)
    h, m = divmod(int(m), 60)
    return f"{h:02d}:{m:02d}:{s:04.1f}"


def deadline_for(exposure, prominences):
    """Latest moment a frame's exposure may end. Only exposures of 1s or more
    need the full buffer-flush guard; a 1/400 frame is clear almost at once."""
    return prominences - (GUARD if exposure >= 1.0 else 0.5)


def layout(totality):
    """Pack full cycles from C2+6.0s, then truncate a final cycle into whatever
    time is left so no part of totality sits idle.

    Returns a list of cycles; each cycle is a list of (trigger_time, ramp_index).
    """
    prominences = totality - PROM_C3
    cycles = []
    start = FIRST_FRAME

    while True:
        # Does a whole cycle fit? Its closing 2s frame is the binding constraint.
        if start + TRIGGER_SPAN + LAST_EXPOSURE <= deadline_for(LAST_EXPOSURE, prominences):
            cycles.append([(start + sum(d for d, *_ in RAMP[1:i + 1]), i)
                           for i in range(len(RAMP))])
            start += CYCLE
            continue

        # Otherwise take as many frames off the front of the ramp as still fit.
        # Delays and exposures both grow along the ramp, so the first frame that
        # misses its deadline ends the cycle.
        partial, t = [], start
        for i, (delay, _shutter, exposure, _mlu, _rs) in enumerate(RAMP):
            if i:
                t += delay
            if t + exposure > deadline_for(exposure, prominences):
                break
            partial.append((t, i))
        if partial:
            cycles.append(partial)
        return cycles


def build(totality):
    cycles = layout(totality)
    prominences = totality - PROM_C3
    n = len(cycles)
    full = sum(1 for c in cycles if len(c) == len(RAMP))
    frames = sum(len(c) for c in cycles)

    last_trigger, last_index = cycles[-1][-1]
    last_end = last_trigger + RAMP[last_index][2]

    lines = [PREAMBLE]
    lines.append("## CORONA BRACKETING #####################")
    lines.append("#")
    lines.append(
        f"# Totality = {label(totality)} ({totality}s). "
        f"Usable window C2+{FIRST_FRAME:.1f}s .. C3-{PROM_C3:.1f}s (= C2+{prominences:.1f}s)."
    )
    lines.append(
        f"# One bracket = {len(RAMP)} frames: {TRIGGER_SPAN:.1f}s of triggers + "
        f"{LAST_EXPOSURE:.1f}s closing exposure,"
    )
    lines.append(
        f"# then {RECOVERY:.1f}s recovery => {CYCLE:.1f}s cycle."
    )
    tail = "" if full == n else f" + 1 truncated ({len(cycles[-1])} frames)"
    lines.append(f"# {full} full cycle{'s' if full != 1 else ''}{tail} = {frames} frames.")
    lines.append(
        f"# First frame C2+{FIRST_FRAME:.1f}s, last exposure ends C2+{last_end:.1f}s, "
        f"{prominences - last_end:.1f}s idle before the C3 prominences burst."
    )
    lines.append("")

    prev_trigger = None
    for c, cycle in enumerate(cycles, start=1):
        truncated = len(cycle) < len(RAMP)
        note = f" (truncated, {len(cycle)}/{len(RAMP)} frames)" if truncated else ""
        end = cycle[-1][0] + RAMP[cycle[-1][1]][2]
        lines.append(
            f"# BRACKETING SEQUENCE {c}/{n}{note} - starts C2+{cycle[0][0]:.1f}s, "
            f"last exposure ends C2+{end:.1f}s"
        )
        for trigger, i in cycle:
            _delay, shutter, _exposure, mlu, rs = RAMP[i]
            if prev_trigger is None:
                ref, dly = "C2", trigger
            else:
                ref, dly = "LAST", round(trigger - prev_trigger, 1)
            lines.append(
                f"TAKEPIC,{ref},+,{offset(dly)},{CAMERA},{shutter},5.6,100,0.000,"
                f"RAW+F-JPG,,{mlu},Corona bracketing {rs} #{c}"
            )
            prev_trigger = trigger
        lines.append("")

    return "\n".join(lines).rstrip("\n") + "\n", full, n, frames, prominences - last_end


def main():
    OUT_DIR.mkdir(exist_ok=True)
    rows = []
    for totality in range(MIN_TOTALITY, MAX_TOTALITY + 1, STEP):
        text, full, n, frames, idle = build(totality)
        path = OUT_DIR / f"{label(totality)}.csv"
        path.write_text(text)
        rows.append((label(totality), full, n - full, frames, idle))

    print(f"{len(rows)} scripts written to {OUT_DIR}")
    print(f"totality {label(MIN_TOTALITY)} .. {label(MAX_TOTALITY)}, {STEP}s steps")
    idles = [r[4] for r in rows]
    print(f"corona frames {min(r[3] for r in rows)} .. {max(r[3] for r in rows)}")
    print(f"idle time     {min(idles):.1f}s .. {max(idles):.1f}s "
          f"(mean {sum(idles) / len(idles):.1f}s)")
    print(f"every script ends with a truncated bracket: "
          f"{all(r[2] == 1 for r in rows)}")


if __name__ == "__main__":
    main()
