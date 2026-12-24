"""Pages broken on purpose: does check.py notice? Usage: mut.py TASK...  4 at a time."""
import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
B=Path('D:/desk9');C='D:/проекты/bench-wt-codex/desktop/check.py'
M=dict(
calendar=dict(
 no_snap=("const SNAP_MIN = 15","const SNAP_MIN = 1"),
 until_excluded=("if (ev.until && dateStr > ev.until) return false;","if (ev.until && dateStr >= ev.until) return false;"),
 weekly_as_daily=("return diffDays(ev.date, dateStr) % 7 === 0;","return true;"),
 total_twice=("totalMin += curEnd - curStart;\n            curStart = s;","totalMin += curEnd - curStart;\n            curStart = s;",),
 overlap_sum=("          if (s <= curEnd) {\n            if (e > curEnd) curEnd = e;\n          } else {","          if (false) {\n          } else {"),
 touching_overlap=("item.startMin < clusterEnd","item.startMin <= clusterEnd","colEnds[c] <= item.startMin","colEnds[c] < item.startMin"),
 covers=("const numCols = colEnds.length;","const numCols = 1; assigned.forEach(a => a.col = 0);"),
 no_day_limit=("const newStartMin = Math.max(0, Math.min(clampedMaxStart, snappedStart));","const newStartMin = snappedStart;"),
 min_zero=("const minEnd = activeDrag.origStartMin + MIN_DURATION;","const minEnd = activeDrag.origStartMin;"),
 other_day_ok=('''        if (endParsed.date > startParsed.date) {
          showMessage("An event must start and end on the same day.");
          return;
        }''',''),
 length_lost=("target.endMin = drag.newEndMin;\n                commitChange","commitChange"),
 html=("escape","")),
seats=dict(
 lonely_ignores_block=("num === 1 || num === 7 ||","num === 1 ||"),
 lonely_counts_old=(" && !isLonely(row, num, takenSet)",""),
 best_offers_lonely=("if (findNewlyLonelySeats(state.taken, seats).length === 0) {","if (true) {"),
 best_row_order=("['F', 'G', 'E', 'H'","['F', 'E', 'G', 'H'"),
 best_from_left=("if (distA !== distB) return distA - distB;",""),
 best_over_aisle=("if (k <= 6) {","if (k <= 1) {"),
 discount_from_7=("if (state.chosen.length >= 6) {","if (state.chosen.length >= 7) {"),
 child_rounded=("return base / 2;","return Math.round(base / 200) * 100;"),
 nine=("const MAX_CHOSEN = 8","const MAX_CHOSEN = 9"),
 clock_runs_on=("          if (state.chosen.length === 0) {\n            state.holdUntil = null;\n          }\n","").__class__(("        if (wasEmpty) {\n          state.holdUntil = Date.now() + HOLD_DURATION_MS;\n        }\n        saveState();\n        syncClock();\n        renderAll();\n      }\n\n      function handleKindChange","        if (state.holdUntil === null) {\n          state.holdUntil = window.__h ??= Date.now() + HOLD_DURATION_MS;\n        }\n        saveState();\n        syncClock();\n        renderAll();\n      }\n\n      function handleKindChange")),
 never_expires=("          expireChoice();\n          return;\n        }\n        renderTimer();\n      }\n\n      function syncClock","          return;\n        }\n        renderTimer();\n      }\n\n      function syncClock"),
 no_arrows=("setActiveSeat(ROWS[nextRowIdx] + nextNum, true);","")),
sequencer=dict(
 timer_drift=("nextNoteTime += getStepDurationSec(nextStepIdx);","nextNoteTime += getStepDurationSec(nextStepIdx) + Math.random() * .01;"),
 short_lookahead=("const SCHEDULE_AHEAD_SEC = 0.08;","const SCHEDULE_AHEAD_SEC = 0.012;"),
 swing_half=("(baseStep / 3)","(baseStep / 2)"),
 swing_long_bar=(": (baseStep - swingOffset)",": baseStep"),
 solo_beats_mute=("if (state.mute[rowIdx]) return false;\n        const anySolo = state.solo.some(Boolean);","const anySolo = state.solo.some(Boolean); if (!anySolo && state.mute[rowIdx]) return false;"),
 mute_only_looks=("if (!isRowAudible(r)) continue;",""),
 no_accent_sound=("triggerInstrument(r, time, state.volumes[r], cell.accent)","triggerInstrument(r, time, state.volumes[r], false)"),
 volume_ignored=("triggerInstrument(r, time, state.volumes[r], cell.accent)","triggerInstrument(r, time, 80, cell.accent)"),
 at_once=("if (stepIdx === 0 && schedulerQueuedPattern !== null)","if (schedulerQueuedPattern !== null)"),
 stroke_many_steps=("updateCurrentHistorySnapshot();\n          saveToStorage();","commitHistory();\n          saveToStorage();"),
 paint_toggles=("if (applyStepPaint(row, col, paintTargetOn)) {\n          updateCurrent","if (applyStepPaint(row, col, !state.patterns[state.shownPattern][row][col].on)) {\n          updateCurrent"),
 share_no_swing=("bytes[p++] = clampInt(st.swing, 0, 100);","bytes[p++] = 0;"),
 silent_broken_link=("showMessage('The share link was invalid or corrupted; started normally instead.', 'error');","")),
)
del M['calendar']['total_twice'];del M['calendar']['html']
def go(j):
    t,n=j;d=B/f'mut/{t}-{n}';d.mkdir(parents=True,exist_ok=True);s=(B/f'ref/{t}/index.html').read_text(encoding='utf-8')
    if n!='-':
        x=M[t][n]
        for a,b in zip(x[::2],x[1::2]):
            if s.count(a)<1:return j,'TEXT NOT FOUND'
            s=s.replace(a,b,1)
    (d/'index.html').write_text(s,encoding='utf-8')
    r=subprocess.run([sys.executable,'-X','utf8',C,t,str(d/'index.html')],capture_output=True,text=True,encoding='utf-8',stdin=subprocess.DEVNULL)
    return j,r.stdout.strip() or r.stderr[-300:]
sel=[a for a in sys.argv[1:] if ':' in a];J=[tuple(a.split(':')) for a in sel]+[(t,n) for t in sys.argv[1:] if ':' not in t for n in ('-',*M[t])]
with ThreadPoolExecutor(4) as x:
    for j,o in x.map(go,J):
        try:o=json.loads(o);print(*j,f"{o['passed']}/{o['of']}",'' if o['failed'] or j[1]=='-' else '   <<< NOT NOTICED',o['failed'],o['notes'] if j[1]=='-' else '',flush=True)
        except ValueError:print(*j,o,flush=True)
