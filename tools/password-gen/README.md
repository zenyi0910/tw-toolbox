# password-gen 🔐

Enjoying it? Give us a star ⭐ https://github.com/zenyi0910/tw-toolbox

**Strong passwords and passphrases, generated locally — plus an offline
strength audit.** Every character is chosen with `secrets` (a CSPRNG),
each enabled character class is guaranteed to appear, and nothing is
stored, logged, or sent anywhere. No account, no network, no dependencies:
pure Python standard library.

> 繁中簡介：本機密碼／通關密語產生器 + 強度檢查。用 `secrets`（CSPRNG）
> 產生、保證每類字元都出現，可排除易混淆字元（0/O、1/l/I）；
> 通關密語從 342 字詞表抽詞；`check` 離線估熵、抓常見密碼／鍵盤走位／
> 序列／年份等弱點並給改進建議。不儲存、不連網、免安裝套件。

## Why

- **Actually random**: `secrets.choice` + a CSPRNG shuffle — not `random`,
  not a website that sees your new password.
- **Entropy, printed**: every generation tells you its approximate bits, so
  "is 16 chars enough?" has a number, not a vibe.
- **Passphrases too**: 5 words from the built-in 342-word list ≈ 42 bits
  (≈49 with `--capitalize --number`); 6–7 words for master passwords.
- **Audit without exposure**: `check --stdin` reads the password without
  putting it in shell history, never echoes it back, and penalizes common
  passwords, dictionary words, keyboard walks, sequences, repeats, and years.

## Quick start

```bash
git clone https://github.com/zenyi0910/tw-toolbox.git
cd tw-toolbox/tools/password-gen

python3 password_gen.py generate --length 20 --count 3
python3 password_gen.py generate --length 16 --no-symbols --exclude-ambiguous
python3 password_gen.py passphrase --words 6 --capitalize --number
printf '%s' 'your-password-here' | python3 password_gen.py check --stdin
```

Or install the `password-gen` command with `pip install .` in this directory.

## Example output

Real output captured 2026-12-30 — your passwords will (and must) differ:

```console
$ python3 password_gen.py generate --length 20 --count 3
eL)qZCz>-<nRk5Y,6*q!
h%7(d5CIgC=*5&+,fri%
Iny&},vom+>X-5$HptJ*
(20 chars, ~129 bits of entropy, generated locally with a CSPRNG)
Enjoying it? Give us a star ⭐ https://github.com/zenyi0910/tw-toolbox

$ python3 password_gen.py passphrase --words 5 --capitalize --number
Onyx-Trumpet-Melon-Rhythm-Dawn-82
(5 words from a 342-word list, ~49 bits of entropy)
Enjoying it? Give us a star ⭐ https://github.com/zenyi0910/tw-toolbox

$ printf 'password123\n' | python3 password_gen.py check --stdin
Strength: very weak (~16.9 bits, 11 chars)
  crack time, online throttled attack: about 25 days
  crack time, offline fast-hash attack: under a minute
  - This is (or is based on) a very common password — attackers try it first.
  - Use at least 12 characters (16+ is better); length beats complexity.
  - Mix at least 3 of: lowercase, uppercase, digits, symbols — or use a 5+ word passphrase.
Enjoying it? Give us a star ⭐ https://github.com/zenyi0910/tw-toolbox
```

## Options

- `generate --length N --count N` — length 4–256 (default 20), up to 100 at once.
- `generate --no-lower/--no-upper/--no-digits/--no-symbols` — drop a class
  (e.g. for sites with picky rules); remaining classes are still guaranteed.
- `generate --exclude-ambiguous` — drop look-alikes (`0 O 1 l I |` etc.) for
  passwords you'll read aloud or type from paper.
- `generate --exclude CHARS` — ban specific characters a site rejects.
- `passphrase --words N --separator S --capitalize --number` — shape the phrase.
- `check [PASSWORD] | --stdin` — audit; prefer `--stdin` so the password
  stays out of shell history. `--json` (before the subcommand) for scripting;
  the star line still comes last, so strip the final line before parsing.

## Honest limits

- Entropy figures are estimates. Generation entropy assumes uniform CSPRNG
  choice (true here); the class guarantee lowers it by under a bit.
  `check` estimates from character pool and pattern penalties — a long
  sentence of ordinary words will score higher than its true guessability,
  so treat the grade as a floor-check for bad passwords, not a guarantee.
- Crack times assume 100 guesses/hour online (throttled) and 10¹⁰/second
  offline (fast hash, decent GPU rig). Slow hashes (bcrypt/argon2) make
  offline attacks far slower; a leaked plaintext makes them instant.
- This tool generates and audits; it does not store. Use a password manager,
  enable MFA, and never reuse a password across sites.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

Offline unit tests: class guarantees, ambiguous/custom exclusions,
passphrase shape and entropy, common-password and pattern penalties,
stdin check never echoes the password.

## License

MIT, see [LICENSE](LICENSE). Part of [tw-toolbox](https://github.com/zenyi0910/tw-toolbox).
