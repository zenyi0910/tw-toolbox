#!/usr/bin/env python3
"""cute-pet: a tiny virtual pet that lives in your terminal.

Adopt a cat, dog, bunny, or fox; feed it, play with it, let it nap, and
watch it blink in ASCII. State is a small JSON file on your own machine
(default ``~/.cute-pet/state.json``) -- no account, no network, no
dependencies beyond the Python standard library.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

STAR_LINE = "Enjoying it? Give us a star ⭐ https://github.com/zenyi0910/tw-toolbox"
SPECIES = ("cat", "dog", "bunny", "fox")
FOODS = {
    "snack": {"fullness": 12, "happiness": 4, "xp": 3, "emoji": "🍪"},
    "meal": {"fullness": 35, "happiness": 6, "xp": 5, "emoji": "🍱"},
    "feast": {"fullness": 60, "happiness": 12, "xp": 8, "emoji": "🍰"},
    "veggie": {"fullness": 20, "happiness": 2, "energy": 5, "xp": 5, "emoji": "🥕"},
}
# Decay per hour away: (fullness, happiness, energy)
DECAY_PER_HOUR = (3.0, 1.0, 2.0)

# {eyes} and {mouth} are filled in from the pet's mood; frame 2 is a blink.
ART = {
    "cat": [
        "  /\\_/\\\n ( {eyes} )\n  > {mouth} <\n /|   |\\\n(_|   |_)",
        "  /\\_/\\\n ( -.- )\n  > {mouth} <\n /|   |\\\n(_|   |_)",
    ],
    "dog": [
        "  __    __\n (  \\__/  )\n  ( {eyes} )\n   \\ {mouth} /\n    \\__/",
        "  __    __\n (  \\__/  )\n  ( -.- )\n   \\ {mouth} /\n    \\__/",
    ],
    "bunny": [
        "   (\\(\\\n   ( {eyes} )\n  o_({mouth})(\")",
        "   (\\(\\\n   ( -.- )\n  o_({mouth})(\")",
    ],
    "fox": [
        "  /\\   /\\\n (  \\_/  )\n  ( {eyes} )\n   \\ {mouth} /\n    \\_/",
        "  /\\   /\\\n (  \\_/  )\n  ( -.- )\n   \\ {mouth} /\n    \\_/",
    ],
}
FACES = {  # mood -> (eyes, mouth)
    "joyful": ("^ ^", "w"),
    "happy": ("o o", "u"),
    "okay": ("o o", "-"),
    "hungry": ("o o", "o"),
    "sleepy": ("- -", "~"),
    "sad": ("; ;", "n"),
}
PHRASES = {
    "joyful": ["Best day ever! Let's do everything!", "I did a happy wiggle. Did you see?"],
    "happy": ["Hi hi! I saved you the sunny spot.", "Today feels like a good-ears day."],
    "okay": ["Just vibing in the terminal.", "I counted the pixels. All present."],
    "hungry": ["My tummy is making tiny drum noises...", "Is it snack o'clock yet?"],
    "sleepy": ["Five more minutes... zzz", "My eyelids are winning."],
    "sad": ["A little playtime would fix this.", "I miss hanging out with you."],
}


def default_state_path() -> Path:
    env = os.environ.get("CUTE_PET_STATE")
    return Path(env).expanduser() if env else Path.home() / ".cute-pet" / "state.json"


def _now() -> datetime:
    return datetime.now(timezone.utc)


def clamp(value: float) -> float:
    return max(0.0, min(100.0, value))


def new_pet(name: str, species: str, now: datetime | None = None) -> dict:
    now = now or _now()
    return {
        "version": 1,
        "name": name,
        "species": species,
        "born_at": now.isoformat(),
        "last_seen_at": now.isoformat(),
        "fullness": 70.0,
        "happiness": 70.0,
        "energy": 80.0,
        "xp": 0,
        "interactions": 0,
    }


def level_of(pet: dict) -> int:
    return 1 + int(pet["xp"]) // 100


def apply_decay(pet: dict, now: datetime | None = None) -> dict:
    """Age the pet for the time since it was last seen (mutates and returns it)."""
    now = now or _now()
    last = datetime.fromisoformat(pet["last_seen_at"])
    hours = max(0.0, (now - last).total_seconds() / 3600.0)
    for key, rate in zip(("fullness", "happiness", "energy"), DECAY_PER_HOUR):
        pet[key] = clamp(pet[key] - rate * hours)
    pet["last_seen_at"] = now.isoformat()
    return pet


def mood_of(pet: dict) -> str:
    if pet["fullness"] < 25:
        return "hungry"
    if pet["energy"] < 20:
        return "sleepy"
    score = (pet["fullness"] + pet["happiness"] + pet["energy"]) / 3
    if score >= 80:
        return "joyful"
    if score >= 60:
        return "happy"
    if score >= 40:
        return "okay"
    return "sad"


def render(pet: dict, frame: int = 0) -> str:
    eyes, mouth = FACES[mood_of(pet)]
    template = ART[pet["species"]][frame % len(ART[pet["species"]])]
    return template.format(eyes=eyes, mouth=mouth)


def bar(value: float, width: int = 16) -> str:
    filled = round(clamp(value) / 100 * width)
    return "█" * filled + "░" * (width - filled)


def age_days(pet: dict, now: datetime | None = None) -> int:
    now = now or _now()
    return max(0, (now - datetime.fromisoformat(pet["born_at"])).days)


def phrase_for(pet: dict) -> str:
    """Deterministic phrase: same pet + same interaction count, same line."""
    options = PHRASES[mood_of(pet)]
    digest = hashlib.sha256(f"{pet['name']}:{pet['interactions']}".encode()).digest()
    return options[digest[0] % len(options)]


def status_text(pet: dict, now: datetime | None = None) -> str:
    mood = mood_of(pet)
    lines = [
        render(pet),
        f"{pet['name']} the {pet['species']} · Lv.{level_of(pet)} · "
        f"{age_days(pet, now)} day(s) old · mood: {mood}",
        f"  fullness  {bar(pet['fullness'])} {pet['fullness']:.0f}/100",
        f"  happiness {bar(pet['happiness'])} {pet['happiness']:.0f}/100",
        f"  energy    {bar(pet['energy'])} {pet['energy']:.0f}/100",
        f'  "{phrase_for(pet)}"',
    ]
    return "\n".join(lines)


def load_pet(path: Path) -> dict | None:
    if not path.exists():
        return None
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def save_pet(path: Path, pet: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(pet, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    tmp.replace(path)


def interact(pet: dict, action: str, food: str = "meal") -> str:
    """Apply one interaction; returns a message. Pure apart from mutating pet."""
    before_level = level_of(pet)
    if action == "feed":
        spec = FOODS[food]
        pet["fullness"] = clamp(pet["fullness"] + spec["fullness"])
        pet["happiness"] = clamp(pet["happiness"] + spec["happiness"])
        pet["energy"] = clamp(pet["energy"] + spec.get("energy", 0))
        pet["xp"] += spec["xp"]
        msg = f"{spec['emoji']} {pet['name']} happily munches the {food}. Nom nom nom!"
    elif action == "play":
        if pet["energy"] < 10:
            return f"{pet['name']} is too sleepy to play. Try `sleep` first."
        pet["happiness"] = clamp(pet["happiness"] + 18)
        pet["energy"] = clamp(pet["energy"] - 15)
        pet["fullness"] = clamp(pet["fullness"] - 8)
        pet["xp"] += 10
        msg = f"🎾 {pet['name']} zooms around the terminal and brings the ball back!"
    elif action == "pet":
        pet["happiness"] = clamp(pet["happiness"] + 10)
        pet["xp"] += 3
        msg = f"💛 {pet['name']} leans into your hand. Purr... er, happy noises."
    elif action == "sleep":
        pet["energy"] = clamp(pet["energy"] + 45)
        pet["fullness"] = clamp(pet["fullness"] - 10)
        pet["happiness"] = clamp(pet["happiness"] + 5)
        pet["xp"] += 2
        msg = f"💤 {pet['name']} naps in a sunbeam and wakes up refreshed."
    else:  # pragma: no cover - argparse restricts choices
        raise ValueError(action)
    pet["interactions"] += 1
    if level_of(pet) > before_level:
        msg += f"\n🎉 Level up! {pet['name']} is now Lv.{level_of(pet)}."
    return msg


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cute-pet", description="A tiny virtual pet that lives in your terminal."
    )
    parser.add_argument("--state", type=Path, default=None,
                        help="state file (default: ~/.cute-pet/state.json or $CUTE_PET_STATE)")
    parser.add_argument("--json", action="store_true", help="print pet state as JSON")
    sub = parser.add_subparsers(dest="command")

    adopt = sub.add_parser("adopt", help="adopt a new pet")
    adopt.add_argument("--name", default="Mochi")
    adopt.add_argument("--species", choices=SPECIES, default="cat")
    adopt.add_argument("--force", action="store_true", help="replace an existing pet")

    sub.add_parser("status", help="show your pet (default)")
    feed = sub.add_parser("feed", help="feed your pet")
    feed.add_argument("food", nargs="?", choices=sorted(FOODS), default="meal")
    sub.add_parser("play", help="play together")
    sub.add_parser("pet", help="give head pats")
    sub.add_parser("sleep", help="let your pet nap")
    sub.add_parser("talk", help="hear what your pet has to say")
    anim = sub.add_parser("animate", help="blink animation in ASCII")
    anim.add_argument("--frames", type=int, default=6)
    anim.add_argument("--delay", type=float, default=0.4, help="seconds per frame")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    path = args.state or default_state_path()
    command = args.command or "status"

    if command == "adopt":
        if load_pet(path) is not None and not args.force:
            print("You already have a pet! Use `adopt --force` to start over.",
                  file=sys.stderr)
            return 2
        pet = new_pet(args.name, args.species)
        save_pet(path, pet)
        print(f"🎉 You adopted {pet['name']} the {pet['species']}!")
        print(status_text(pet))
        print(STAR_LINE)
        return 0

    pet = load_pet(path)
    if pet is None:
        print("No pet yet. Adopt one:  cute-pet adopt --name Mochi --species cat",
              file=sys.stderr)
        return 2
    apply_decay(pet)

    if command == "animate":
        if args.frames < 1:
            print("--frames must be at least 1", file=sys.stderr)
            return 2
        for i in range(args.frames):
            if sys.stdout.isatty() and i:
                print("\033[2J\033[H", end="")
            print(render(pet, frame=i))
            print(f"{pet['name']} · mood: {mood_of(pet)}")
            if i < args.frames - 1 and args.delay > 0:
                time.sleep(args.delay)
        save_pet(path, pet)
        print(STAR_LINE)
        return 0

    if command in ("feed", "play", "pet", "sleep"):
        print(interact(pet, command, getattr(args, "food", "meal")))
    elif command == "talk":
        pet["interactions"] += 1
        print(render(pet))
        print(f'{pet["name"]}: "{phrase_for(pet)}"')
        save_pet(path, pet)
        print(STAR_LINE)
        return 0

    save_pet(path, pet)
    if args.json:
        print(json.dumps({**pet, "mood": mood_of(pet), "level": level_of(pet)},
                         ensure_ascii=False, indent=2))
    else:
        print(status_text(pet))
    print(STAR_LINE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
