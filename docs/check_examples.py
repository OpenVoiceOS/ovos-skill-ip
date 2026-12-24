"""Compare the tables in the README and docs/ with the source files.

Reads the sources as text. It imports nothing from the skill.
"""
import ast
import json
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCALE = ROOT / "locale"
GROUP = re.compile(r"\(([^()\[\]]*)\)|\[([^()\[\]]*)\]")
errors = []


def check(ok, what):
    if not ok:
        errors.append(what)


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def norm(text):
    return " ".join(text.split()).lower()


def expand(template):
    match = GROUP.search(template)
    if not match:
        return {norm(template)}
    options = match[1].split("|") if match[1] is not None else match[2].split("|") + [""]
    return set().union(*(expand(template[:match.start()] + o + template[match.end():])
                         for o in options))


def sentences(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    return set().union(set(), *(expand(line) for line in lines if line.strip()))


def rows(text, heading):
    """Cells of the data rows of the first table under a heading."""
    section = text.split(f"\n## {heading}\n")[1].split("\n## ")[0]
    table = [line for line in section.splitlines() if line.startswith("|")]
    return [[c.strip() for c in line.strip("|").split("|")] for line in table[2:]]


def quoted(cell):
    return re.findall(r'"([^"]+)"', cell)


# Source facts
source = read("__init__.py")
tree = ast.parse(source)
constants = {n.targets[0].id: n.value.value for n in tree.body if isinstance(n, ast.Assign)}
skill = next(n for n in tree.body if isinstance(n, ast.ClassDef))
methods = {n.name: n for n in skill.body if isinstance(n, ast.FunctionDef)}


def dialogs_of(name):
    found = set()
    for node in ast.walk(methods[name]):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if node.func.attr == "speak_dialog":
                found.add(node.args[0].value)
            elif node.func.attr in methods and ast.unparse(node.func.value) == "self":
                found |= dialogs_of(node.func.attr)
    return found


intents = {d.args[0].value: dialogs_of(name)
           for name, method in methods.items() for d in method.decorator_list
           if isinstance(d, ast.Call) and d.func.id == "intent_handler"}
locales = {d.name for d in LOCALE.iterdir() if d.is_dir()}
en_answers = set().union(*(sentences(p) for p in (LOCALE / "en-US").glob("*.dialog")))
en_intents = set().union(*(sentences(p) for p in (LOCALE / "en-US").glob("*.intent")))
project = tomllib.loads(read("pyproject.toml"))["project"]
skill_id = next(iter(project["entry-points"]["ovos.plugin.skill"]))

readme = read("README.md")
voice = read("docs/voice-commands.md")
bus = read("docs/bus-messages.md")

# README
check(f"uv pip install --prerelease=allow {project['name']}\n" in readme, "README install line")
say = rows(readme, "What to say")
for you, _, answer in say:
    check(norm(quoted(you)[0]) in en_intents, f"README sentence not in en-US: {you}")
    for text in quoted(answer):
        check(norm(text) in en_answers, f"README answer not in en-US: {text}")
others = re.findall(r'"([^"]+)" \(([a-z]{2}-[A-Z]{2})\)', readme)
check(len(others) == 3, "README other-language sentences")
for text, lang in others:
    found = set().union(*(sentences(p) for p in (LOCALE / lang).glob("*.intent")))
    check(norm(text) in found, f"README sentence not in {lang}: {text}")

# Intent table
table = rows(voice, "Intents")
listed = {cells[0].strip("`"): set(re.findall(r"`([^`]+)`", cells[2])) for cells in table}
check(listed == intents, f"intent table differs from __init__.py: {listed} != {intents}")
check(set(intents) == {p.name for p in (LOCALE / "en-US").glob("*.intent")}, "en-US intent files")
for name, example, _ in table:
    path = LOCALE / "en-US" / name.strip("`")
    check(path.is_file() and norm(quoted(example)[0]) in sentences(path),
          f"example of {name} is not in the file: {example}")

# Error answers
for _, answer in rows(voice, "Errors"):
    check(norm(quoted(answer)[0]) in en_answers, f"error answer not in en-US: {answer}")

# Language table
languages = rows(voice, "Languages")
supported = [c for c in languages if c[1] != "not supported"]
check({c[0] for c in supported} == locales, "language table differs from locale/")
check(len(languages) == len({c[0] for c in languages}), "duplicate language row")
for code, example, dialog in languages:
    if example == "not supported":
        check(code not in locales and dialog == "not supported", f"{code} row")
        continue
    check(norm(quoted(example)[0]) in sentences(LOCALE / code / "ip.intent"),
          f"{code} example is not in ip.intent: {example}")
    has = (LOCALE / code / "network_info_unavailable.dialog").is_file()
    check(dialog == ("yes" if has else "no"), f"{code} dialog column")

# Bus page and constants
keys = {n.slice.value for n in ast.walk(tree)
        if isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name)
        and n.value.id == "info"}
check({c[0].strip("`") for c in rows(bus, "Response data")} == keys, "response keys")
for cells in rows(bus, "Request and response"):
    check(f'"{cells[0].strip("`")}"' in source, f"message not in __init__.py: {cells[0]}")
check(f"maximum of {constants['NETWORK_INFO_TIMEOUT']} seconds" in bus, "PHAL timeout")
check(f"timeout of {constants['PUBLIC_IP_TIMEOUT']} seconds" in voice, "public IP timeout")
check(constants["PUBLIC_IP_URL"] in voice and constants["PUBLIC_IP_URL"] in readme, "public IP URL")
check(f"`{skill_id}`" in voice, "skill id")
example = json.loads(bus.split("```json\n")[1].split("```")[0])
check(set(example) == keys, "response example keys")

print(f"compared: {len(say)} README rows, {len(others)} other-language sentences, "
      f"{len(intents)} intents, {len(languages)} language rows, {len(keys)} response keys")
for error in errors:
    print("DIFF", error)
print(f"differences: {len(errors)}")
raise SystemExit(1 if errors else 0)
