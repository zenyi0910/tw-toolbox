# cute-pet 🐱

Enjoying it? Give us a star ⭐ https://github.com/zenyi0910/tw-toolbox

**A tiny virtual pet that lives in your terminal.** Adopt a cat, dog, bunny,
or fox; feed it, play with it, give it head pats, let it nap, and watch it
blink in ASCII. It gets hungry and sleepy while you're away, levels up as
you hang out, and has opinions. No account, no network, no dependencies —
pure Python standard library, state in one small JSON file on your machine.

> 繁中簡介：終端機裡的電子寵物。領養貓／狗／兔／狐，餵食、玩耍、摸頭、睡覺，
> ASCII 動畫眨眼，離開太久會餓會累，互動累積經驗升級。狀態只存本機
> `~/.cute-pet/state.json`，免帳號、免連網、免安裝套件。

## Why

- **Zero install friction**: one `.py` file, Python 3.10+ standard library only.
- **It remembers you**: fullness / happiness / energy decay in real time
  between visits; mood (joyful → hungry / sleepy / sad) shows on its face.
- **Actually interactive**: `feed` (snack / meal / feast / veggie), `play`,
  `pet`, `sleep`, `talk`, and a blinking `animate` mode.
- **Private by design**: everything stays in `~/.cute-pet/state.json`
  (override with `--state PATH` or `$CUTE_PET_STATE`). Delete the file,
  delete the pet. 🥺

## Quick start

```bash
git clone https://github.com/zenyi0910/tw-toolbox.git
cd tw-toolbox/tools/cute-pet

python3 cute_pet.py adopt --name Mochi --species cat   # cat | dog | bunny | fox
python3 cute_pet.py            # check on your pet (default: status)
python3 cute_pet.py feed feast # snack | meal | feast | veggie
python3 cute_pet.py play
python3 cute_pet.py pet
python3 cute_pet.py sleep
python3 cute_pet.py talk
python3 cute_pet.py animate --frames 12 --delay 0.3
```

Or install the `cute-pet` command with `pip install .` in this directory.

## Example output

Real output captured 2026-12-30 (state file redirected to `/tmp` so the
demo pet doesn't overwrite anyone's real one):

```console
$ python3 cute_pet.py --state /tmp/pet2.json adopt --name Mochi --species cat
🎉 You adopted Mochi the cat!
  /\_/\
 ( o o )
  > u <
 /|   |\
(_|   |_)
Mochi the cat · Lv.1 · 0 day(s) old · mood: happy
  fullness  ███████████░░░░░ 70/100
  happiness ███████████░░░░░ 70/100
  energy    █████████████░░░ 80/100
  "Hi hi! I saved you the sunny spot."
Enjoying it? Give us a star ⭐ https://github.com/zenyi0910/tw-toolbox

$ python3 cute_pet.py --state /tmp/pet2.json play
🎾 Mochi zooms around the terminal and brings the ball back!
  /\_/\
 ( o o )
  > u <
 /|   |\
(_|   |_)
Mochi the cat · Lv.1 · 0 day(s) old · mood: happy
  fullness  ██████████░░░░░░ 62/100
  happiness ██████████████░░ 88/100
  energy    ██████████░░░░░░ 65/100
  "Today feels like a good-ears day."
Enjoying it? Give us a star ⭐ https://github.com/zenyi0910/tw-toolbox
```

## Options

- `--state PATH` — use a different state file (great for one pet per project!).
- `--json` (before the subcommand) — print pet state as JSON for scripting;
  the star line still comes last, so strip the final line before parsing.
- `adopt --force` — start over with a new pet (the old one is replaced).

## Tests

```bash
python3 -m unittest discover -s tests -v
```

Offline unit tests: decay/mood/level logic, every interaction, CLI flow
with a temporary state file.

## License

MIT, see [LICENSE](LICENSE). Part of [tw-toolbox](https://github.com/zenyi0910/tw-toolbox).
