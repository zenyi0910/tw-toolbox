#!/usr/bin/env python3
"""password-gen: strong passwords and passphrases, generated locally.

Uses ``secrets`` (a CSPRNG) for every choice, guarantees each enabled
character class appears, and can audit a password's strength offline.
Nothing is stored, logged, or sent anywhere. Pure standard library.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import secrets
import string
import sys

STAR_LINE = "Enjoying it? Give us a star ⭐ https://github.com/zenyi0910/tw-toolbox"
AMBIGUOUS = set("0O1lI|`'\"")
# 340+ short, concrete, easy-to-type words for passphrases.
WORDS = """apple river tiger cloud stone ocean maple lemon eagle piano
bridge garden silver winter summer autumn spring harbor meadow forest island
desert valley canyon glacier lagoon comet meteor planet rocket satellite telescope
violin guitar trumpet banjo cello flute drum harp melody rhythm
coffee cocoa vanilla cinnamon ginger pepper basil mint honey almond
walnut chestnut apricot peach pear plum mango kiwi melon berry
falcon sparrow robin owl heron crane penguin otter beaver badger
lynx wolf fox deer moose bison camel zebra giraffe koala
panda lemur monkey donkey pony goat sheep chicken duck goose
turtle frog toad snake lizard gecko snail crab shrimp squid
whale dolphin shark octopus jellyfish coral pearl shell anchor sail
lighthouse beacon compass lantern candle mirror window door castle tower
cabin cottage barn market temple museum library theater bakery workshop
hammer wrench ladder bucket basket bottle kettle teapot spoon fork
plate bowl cup mug jar box key lock chain rope
wheel gear lever pulley magnet battery circuit laser radar sonar
crystal diamond ruby emerald sapphire topaz opal quartz marble granite
copper bronze iron steel tin zinc nickel cobalt chrome titanium
velvet silk cotton linen wool leather denim canvas satin lace
amber ivory shellfish jade onyx moonstone garnet jasper agate basalt
sunrise sunset twilight dawn dusk rainbow thunder lightning breeze frost
snowflake icicle raindrop puddle stream waterfall pond lake marsh cliff
cave tunnel volcano crater dune oasis prairie tundra savanna jungle
orchard vineyard pasture ranch stable corral fence gate path trail
summit ridge peak slope gorge ravine plateau mesa butte fjord
bay cove inlet strait channel delta reef atoll shore beach
badlands seaport marina dock pier wharf ferry canoe kayak raft
bicycle scooter wagon carriage train tram subway shuttle glider balloon
kite parachute helmet goggles backpack tent campfire hammock sextant map
journal pencil crayon marker chalk brush sketchpad easel palette sketch
novel poem story fable legend myth saga ballad sonnet haiku
puzzle riddle maze chess domino dice cards token trophy medal
crown throne scepter jewel treasure vault secret cipher conundrum enigma
orbit gravity eclipse solstice equinox aurora nebula quasar pulsar asteroid
""".split()
WORDS = sorted(set(WORDS))
COMMON = {
    "password", "123456", "123456789", "12345", "12345678", "qwerty", "abc123",
    "football", "monkey", "letmein", "dragon", "111111", "baseball", "iloveyou",
    "trustno1", "sunshine", "master", "welcome", "shadow", "ashley", "michael",
    "ninja", "mustang", "password1", "1234567890", "admin", "login", "princess",
    "solo", "starwars", "whatever", "freedom", "qazwsx", "charlie", "aa123456",
    "donald", "passw0rd", "superman", "killer", "hockey", "george", "computer",
    "michelle", "jessica", "pepper", "1111", "zxcvbnm", "555555", "11111111",
    "131313", "freedom1", "7777777", "pass", "maggie", "159753", "aaaaaa",
    "ginger", "princess1", "joshua", "cheese", "amanda", "summer", "love",
    "ashley1", "696969", "nicole", "chelsea", "biteme", "matthew", "access",
    "yankees", "987654321", "dallas", "austin", "thunder", "taylor", "matrix",
}
KEYBOARD_ROWS = ("qwertyuiop", "asdfghjkl", "zxcvbnm", "1234567890")


def char_classes(lower=True, upper=True, digits=True, symbols=True,
                 exclude_ambiguous=False, exclude="") -> list[str]:
    pools = []
    if lower:
        pools.append(string.ascii_lowercase)
    if upper:
        pools.append(string.ascii_uppercase)
    if digits:
        pools.append(string.digits)
    if symbols:
        pools.append("!@#$%^&*()-_=+[]{};:,.<>?")
    banned = set(exclude) | (AMBIGUOUS if exclude_ambiguous else set())
    pools = ["".join(c for c in pool if c not in banned) for pool in pools]
    return [pool for pool in pools if pool]


def generate_password(length=20, pools=None, rng=secrets) -> str:
    pools = pools if pools is not None else char_classes()
    if not pools:
        raise ValueError("at least one character class must be enabled")
    if length < len(pools):
        raise ValueError(f"length must be at least {len(pools)} "
                         "to include every enabled class")
    chars = [rng.choice(pool) for pool in pools]  # guarantee each class
    alphabet = "".join(pools)
    chars += [rng.choice(alphabet) for _ in range(length - len(pools))]
    # Fisher-Yates with the CSPRNG so guaranteed chars are not up front.
    for i in range(len(chars) - 1, 0, -1):
        j = rng.randbelow(i + 1)
        chars[i], chars[j] = chars[j], chars[i]
    return "".join(chars)


def password_entropy_bits(length: int, pools: list[str]) -> float:
    """Entropy of a uniformly random password from these pools.

    Slightly optimistic because one character per class is guaranteed;
    the difference is under a bit at typical lengths.
    """
    return length * math.log2(sum(len(p) for p in pools))


def generate_passphrase(words=5, separator="-", capitalize=False,
                        add_number=False, rng=secrets) -> str:
    if words < 3:
        raise ValueError("a passphrase needs at least 3 words")
    picked = [rng.choice(WORDS) for _ in range(words)]
    if capitalize:
        picked = [w.capitalize() for w in picked]
    phrase = separator.join(picked)
    if add_number:
        phrase += separator + str(rng.randbelow(90) + 10)
    return phrase


def passphrase_entropy_bits(words: int, add_number: bool = False) -> float:
    bits = words * math.log2(len(WORDS))
    return bits + (math.log2(90) if add_number else 0)


def _pool_size(password: str) -> int:
    size = 0
    if any(c.islower() for c in password):
        size += 26
    if any(c.isupper() for c in password):
        size += 26
    if any(c.isdigit() for c in password):
        size += 10
    if any(not c.isalnum() for c in password):
        size += 33
    return size


def _penalties(password: str) -> tuple[float, list[str]]:
    """Entropy penalties + human feedback for predictable patterns."""
    penalty, feedback = 0.0, []
    lowered = password.lower()
    if lowered in COMMON or re.sub(r"\d+$", "", lowered) in COMMON:
        penalty += 40
        feedback.append("This is (or is based on) a very common password — "
                        "attackers try it first.")
    for word in WORDS:
        if len(word) >= 5 and word in lowered:
            penalty += 8
            feedback.append(f"Contains the dictionary word '{word}'.")
            break
    for row in KEYBOARD_ROWS + tuple(r[::-1] for r in KEYBOARD_ROWS):
        if any(row[i:i + 4] in lowered for i in range(len(row) - 3)):
            penalty += 10
            feedback.append("Contains a keyboard walk (e.g. qwerty / asdf).")
            break
    if re.search(r"(.)\1\1", password):
        penalty += 6
        feedback.append("Has a character repeated 3+ times in a row.")
    sequences = ("abcdefghijklmnopqrstuvwxyz", "0123456789")
    for seq in sequences + tuple(s[::-1] for s in sequences):
        if any(seq[i:i + 4] in lowered for i in range(len(seq) - 3)):
            penalty += 10
            feedback.append("Contains a sequence like abcd or 1234.")
            break
    if re.search(r"(19|20)\d\d", password):
        penalty += 6
        feedback.append("Contains a year — easy to guess from a profile.")
    if len(password) < 12:
        feedback.append("Use at least 12 characters (16+ is better); "
                        "length beats complexity.")
    classes = sum(bool(re.search(p, password))
                  for p in (r"[a-z]", r"[A-Z]", r"\d", r"[^A-Za-z0-9]"))
    if classes < 3:
        feedback.append("Mix at least 3 of: lowercase, uppercase, digits, symbols "
                        "— or use a 5+ word passphrase.")
    return penalty, feedback


def check_strength(password: str) -> dict:
    if not password:
        raise ValueError("empty password")
    raw = len(password) * math.log2(max(_pool_size(password), 2))
    penalty, feedback = _penalties(password)
    bits = max(0.0, raw - penalty)
    if password.lower() in COMMON:
        bits = min(bits, 10.0)
    grade = ("very weak" if bits < 28 else "weak" if bits < 36 else
             "fair" if bits < 60 else "strong" if bits < 80 else
             "very strong" if bits < 100 else "excellent")
    return {
        "length": len(password),
        "entropy_bits": round(bits, 1),
        "grade": grade,
        # Average guesses = 2^(bits-1); online throttled vs offline fast hash.
        "crack_time_online": _human_time(2 ** max(bits - 1, 0) / 100 * 3600),
        "crack_time_offline": _human_time(2 ** max(bits - 1, 0) / 1e10),
        "feedback": feedback or ["No obvious patterns found. Still store it in a "
                                  "password manager and never reuse it."],
    }


def _human_time(seconds: float) -> str:
    if seconds < 60:
        return "under a minute"
    for name, size in (("years", 365.25 * 86400), ("days", 86400),
                       ("hours", 3600), ("minutes", 60)):
        if seconds >= size:
            value = seconds / size
            if name == "years" and value > 1e12:
                return "trillions of years"
            return f"about {value:,.0f} {name}"
    return "under a minute"  # pragma: no cover


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="password-gen",
        description="Generate strong passwords/passphrases and audit strength, locally.")
    parser.add_argument("--json", action="store_true", help="JSON output for check")
    sub = parser.add_subparsers(dest="command")

    gen = sub.add_parser("generate", help="generate password(s) (default)")
    gen.add_argument("--length", type=int, default=20)
    gen.add_argument("--count", type=int, default=1)
    gen.add_argument("--no-lower", action="store_true")
    gen.add_argument("--no-upper", action="store_true")
    gen.add_argument("--no-digits", action="store_true")
    gen.add_argument("--no-symbols", action="store_true")
    gen.add_argument("--exclude-ambiguous", action="store_true",
                     help="drop look-alikes such as 0/O and 1/l/I")
    gen.add_argument("--exclude", default="", help="extra characters to exclude")

    phrase = sub.add_parser("passphrase", help="generate a word passphrase")
    phrase.add_argument("--words", type=int, default=5)
    phrase.add_argument("--count", type=int, default=1)
    phrase.add_argument("--separator", default="-")
    phrase.add_argument("--capitalize", action="store_true")
    phrase.add_argument("--number", action="store_true", help="append a 2-digit number")

    check = sub.add_parser("check", help="audit a password's strength (never stored)")
    check.add_argument("password", nargs="?", default=None,
                       help="omit and use --stdin to keep it out of shell history")
    check.add_argument("--stdin", action="store_true", help="read password from stdin")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    command = args.command or "generate"
    if command == "generate" and not hasattr(args, "length"):
        args = build_parser().parse_args(["generate"])
    try:
        if command == "generate":
            if not 4 <= args.length <= 256:
                raise ValueError("--length must be between 4 and 256")
            if not 1 <= args.count <= 100:
                raise ValueError("--count must be between 1 and 100")
            pools = char_classes(not args.no_lower, not args.no_upper,
                                 not args.no_digits, not args.no_symbols,
                                 args.exclude_ambiguous, args.exclude)
            for _ in range(args.count):
                print(generate_password(args.length, pools))
            bits = password_entropy_bits(args.length, pools)
            print(f"({args.length} chars, ~{bits:.0f} bits of entropy, "
                  "generated locally with a CSPRNG)")
        elif command == "passphrase":
            if not 1 <= args.count <= 100:
                raise ValueError("--count must be between 1 and 100")
            for _ in range(args.count):
                print(generate_passphrase(args.words, args.separator,
                                          args.capitalize, args.number))
            bits = passphrase_entropy_bits(args.words, args.number)
            print(f"({args.words} words from a {len(WORDS)}-word list, "
                  f"~{bits:.0f} bits of entropy)")
        else:  # check
            password = sys.stdin.readline().rstrip("\n") if args.stdin else args.password
            if not password:
                print("Provide a password or use --stdin.", file=sys.stderr)
                return 2
            result = check_strength(password)
            if args.json:
                print(json.dumps(result, ensure_ascii=False, indent=2))
            else:
                print(f"Strength: {result['grade']} "
                      f"(~{result['entropy_bits']} bits, {result['length']} chars)")
                print(f"  crack time, online throttled attack: {result['crack_time_online']}")
                print(f"  crack time, offline fast-hash attack: {result['crack_time_offline']}")
                for tip in result["feedback"]:
                    print(f"  - {tip}")
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print(STAR_LINE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
