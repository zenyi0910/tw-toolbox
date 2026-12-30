# pomodoro 🍅

Enjoying it? Give us a star ⭐ https://github.com/zenyi0910/tw-toolbox

**A Pomodoro focus timer that lives in your terminal.** Classic 25/5 cycles
with a live progress bar, a terminal bell when each phase ends, long breaks
every fourth block, and a local session log so you can see your focus
history. No account, no network, no dependencies — pure Python standard
library.

> 繁中簡介：終端機番茄鐘。25 分鐘專注／5 分鐘休息（可自訂），即時進度條、
> 階段結束響終端機 bell，每 4 輪自動長休息，完成紀錄存本機
> `~/.pomodoro/sessions.jsonl`，`stats` 看今日／近 7 天專注量。
> 免帳號、免連網、免安裝套件。

## Why

- **Zero install friction**: one `.py` file, Python 3.10+ standard library only.
- **Stays out of the way**: one progress line updating in place on a TTY;
  a bell (not a popup, not an account) when it's time to switch.
- **Honest history**: finished sessions append to a plain JSONL log you own;
  `stats` totals today / last 7 days / all time. Interrupted sessions are
  not logged as if they happened.
- **Flexible**: custom work/break lengths, cycle count, long-break cadence,
  and a `--task` label so the log says what the focus was for.

## Quick start

```bash
git clone https://github.com/zenyi0910/tw-toolbox.git
cd tw-toolbox/tools/pomodoro

python3 pomodoro.py start --task "write the report"   # 4 × (25 focus + 5 break)
python3 pomodoro.py start --work 50 --break 10 --cycles 2
python3 pomodoro.py plan --cycles 4 --task "write the report"  # preview, no timer
python3 pomodoro.py stats
```

Or install the `pomodoro` command with `pip install .` in this directory.

## Example output

Real output captured 2026-12-30. Durations are minutes and may be fractional,
so the demo below runs a 2-cycle session in about 3 seconds
(`--work 0.02` ≈ 1.2 s); a real session just uses `--work 25 --break 5`.
The terminal bell rings at each `✅` line (invisible in text, audible in
your terminal; silence it with `--no-bell`).

```console
$ python3 pomodoro.py --log /tmp/pomo2.jsonl start --work 0.02 --break 0.01 --cycles 2 --tick 0.6 --task demo
🍅 Focus #1 (00:01) — demo
  [░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░] 00:01 left
  [███████████████░░░░░░░░░░░░░░░] 00:01 left
  [██████████████████████████████] 00:00 left
✅ 🍅 Focus #1 done!
☕ Break #1 (00:01)
  [░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░] 00:01 left
  [██████████████████████████████] 00:00 left
✅ ☕ Break #1 done!
🍅 Focus #2 (00:01) — demo
  [░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░] 00:01 left
  [███████████████░░░░░░░░░░░░░░░] 00:01 left
  [██████████████████████████████] 00:00 left
✅ 🍅 Focus #2 done!
🎉 Session complete: 2 focus block(s), 0.04 focus min on: demo.
Enjoying it? Give us a star ⭐ https://github.com/zenyi0910/tw-toolbox

$ python3 pomodoro.py --log /tmp/pomo2.jsonl stats
🍅 Pomodoro stats
  sessions logged:    1
  focus blocks done:  2
  total focus:        0.04 min
  today:              0.04 min
  last 7 days:        0.04 min
Enjoying it? Give us a star ⭐ https://github.com/zenyi0910/tw-toolbox
```

## Options

- `start --work/--break/--long-break MINUTES` — phase lengths (default 25/5/15).
- `start --cycles N --long-every N` — focus blocks (default 4) and long-break
  cadence (default every 4).
- `start --task TEXT` — label shown during focus and stored in the log.
- `start --no-bell` / `--no-log` — silence the bell / skip recording.
- `--log PATH` (before the subcommand) — different log file
  (default `~/.pomodoro/sessions.jsonl`, or `$POMODORO_LOG`).
- `--json stats` — stats as JSON (star line still last; strip it to parse).
- Ctrl+C stops cleanly; the partial session is not logged.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

Offline unit tests with a fake clock: schedule shape, long-break placement,
progress bar, bell on/off, log + stats aggregation, CLI flow.

## License

MIT, see [LICENSE](LICENSE). Part of [tw-toolbox](https://github.com/zenyi0910/tw-toolbox).
