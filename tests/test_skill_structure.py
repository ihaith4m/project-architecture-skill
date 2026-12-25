"""The skill keeps to its own advice: core knows no language, and dependencies point one way.

    SKILL.md  ->  stacks/<name>  ->  core
              ->  core, tools, templates

A "dependency" here is a Markdown link. SKILL.md links every page directly, because an
assistant may read only part of a file that it reaches through another file.
"""
import re
import shutil
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills" / "project-architecture"
SECTIONS = ["Layout", "Rules", "Example", "Mistakes to catch"]
STATUSES = {"draft", "trialled"}
MAX_LINES = {"SKILL.md": 100}
MAX_LINES_DEFAULT = 250
CONTENTS_FROM = 100
# Names are matched with their capital letter, so that "react to" and "swift" stay ordinary English.
LANGUAGE_NAMES = re.compile(
    r"\b(PHP|Laravel|Symfony|Composer|TypeScript|JavaScript|Node\.?js|npm|React|Vue|Electron|Python|Django|Java|Spring|"
    r"Golang|Rust|Kotlin|Swift|Flutter|Ruby|Rails|Dart)\b|C#|\.NET\b")
EXTENSIONS = re.compile(r"\.(php|tsx?|jsx?|py|java|cs|go|rs|kt|rb|swift|dart)\b", re.I)


def links(path):
    text = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.S)
    return [t.split("#")[0] for t in re.findall(r"\]\(([^)]+)\)", text) if not re.match(r"https?:|#", t)]


def header(guide, key):
    match = re.search(r"^%s: (.+)$" % key, guide.read_text(encoding="utf-8"), re.M)
    return match.group(1).strip() if match else None


def index_rows(root):
    """Rows of the stack table in SKILL.md: name -> status."""
    text = (root / "SKILL.md").read_text(encoding="utf-8")
    return dict(re.findall(r"^\| ([a-z][\w-]*) \| .+ \| (\w+) \|$", text, re.M))

def may_link(source, target, bases):
    """source and target are path parts relative to the skill."""
    area = source[0]
    if area == "SKILL.md":
        return True
    if area != "stacks":
        return target[0] == area
    if target[0] == "stacks":
        return target[1] in {source[1], bases.get(source[1])}
    return target[0] in {"core", "tools"}

def violations(root):
    found = []
    stacks = {p.name: p for p in (root / "stacks").iterdir() if p.is_dir()}
    index = index_rows(root)

    for name in sorted(set(stacks) ^ set(index)):
        found.append("[index] stacks/%s needs both a folder and a row in the SKILL.md table that starts '| %s |' "
                     "and ends '| draft |' or '| trialled |', in lowercase" % (name, name))
    bases = {}
    for name, folder in stacks.items():
        for required in ("guide.md", "enforcement.md"):
            if not (folder / required).is_file():
                found.append("[shape] stacks/%s has no %s" % (name, required))
        guide = folder / "guide.md"
        if not guide.is_file():
            continue
        headings = re.findall(r"^## (.+)$", re.sub(r"```.*?```", "", guide.read_text(encoding="utf-8"), flags=re.S), re.M)
        if headings != SECTIONS:
            found.append("[shape] stacks/%s/guide.md must have the sections %s" % (name, ", ".join(SECTIONS)))
        if re.search(r"Delete this paragraph|^# Name of the stack", guide.read_text(encoding="utf-8"), re.M):
            found.append("[shape] stacks/%s/guide.md still contains text from the template" % name)
        bases[name], status = header(guide, "Builds on"), header(guide, "Status")
        if status not in STATUSES or bases[name] not in {"core", *stacks}:
            found.append("[shape] stacks/%s/guide.md needs valid 'Status:' and 'Builds on:' lines" % name)
        if name in index and index[name] != status:
            found.append("[index] SKILL.md disagrees with the status in stacks/%s/guide.md" % name)

    for path in (root / "core").rglob("*.md"):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            word = LANGUAGE_NAMES.search(line) or EXTENSIONS.search(line)
            if word:
                found.append("[core] core/%s:%d names '%s', which looks like a language or framework; core/ must hold "
                             "for every language, so move it to stacks/ or reword" % (path.name, number, word.group(0)))

    graph = {}
    entry_links = {Path(link) for link in links(root / "SKILL.md")}
    for path in root.rglob("*.md"):
        source = path.relative_to(root)
        graph[source] = []
        for link in links(path):
            target = (path.parent / link).resolve()
            if not target.is_file() or root.resolve() not in target.parents:
                found.append("[link] %s -> %s does not exist" % (source.as_posix(), link))
                continue
            target = target.relative_to(root.resolve())
            graph[source].append(target)
            if not may_link(source.parts, target.parts, bases):
                found.append("[direction] %s must not link to %s" % (source.as_posix(), target.as_posix()))
        count = len(path.read_text(encoding="utf-8").splitlines())
        if count > MAX_LINES.get(source.as_posix(), MAX_LINES_DEFAULT):
            found.append("[length] %s has %d lines" % (source.as_posix(), count))
        if count > CONTENTS_FROM and source.name != "SKILL.md" and "\nContents: " not in path.read_text(encoding="utf-8"):
            found.append("[contents] %s is long and needs a contents line" % source.as_posix())
        if source.name != "SKILL.md" and source not in entry_links:
            found.append("[depth] SKILL.md must link to %s directly" % source.as_posix())

    seen, queue = set(), [Path("SKILL.md")]
    while queue:
        here = queue.pop()
        if here not in seen:
            seen.add(here)
            queue.extend(graph.get(here, []))
    for path in root.rglob("*"):
        if path.is_file() and "__pycache__" not in path.parts and path.relative_to(root) not in seen:
            found.append("[orphan] nothing links to %s; link it from SKILL.md or from a page in its own folder"
                         % path.relative_to(root).as_posix())
    return found


class SkillStructure(unittest.TestCase):
    def test_the_skill_follows_its_own_rules(self):
        found = violations(SKILL)
        self.assertFalse(found, "\n" + "\n".join(found) + "\nSee CONTRIBUTING.md, 'Add or improve a stack'.")

    def test_the_stack_template_has_the_required_sections(self):
        template = (SKILL.parent.parent / "stack-template" / "guide.md").read_text(encoding="utf-8")
        self.assertEqual(SECTIONS, re.findall(r"^## (.+)$", template, re.M))

    def test_frontmatter(self):
        front = re.match(r"---\nname: (.+)\ndescription: (.+)\n(?:[a-z-]+:.*\n|  .+\n)*---\n",
                         (SKILL / "SKILL.md").read_text(encoding="utf-8"))
        self.assertIsNotNone(front, "SKILL.md must start with name and description lines between --- lines")
        self.assertEqual(SKILL.name, front.group(1))
        self.assertLessEqual(len(front.group(2)), 1024)
        self.assertNotRegex(front.group(2), r"[<>]|: | #")

    def test_each_rule_bites(self):
        def append(name, text):
            def plant(root):
                with (root / name).open("a", encoding="utf-8") as f:
                    f.write("\n" + text + "\n")
            return plant
        mistakes = [
            ("[core]", append("core/layers.md", "Use a Laravel action.")),
            ("[direction]", append("core/layers.md", "[x](../stacks/php/guide.md)")),
            ("[direction]", append("stacks/go/guide.md", "[x](../php/guide.md)")),
            ("[direction]", append("core/layers.md", "[x](../tools/README.md)")),
            ("[contents]", append("core/layers.md", "\n" * 100)),
            ("[depth]", lambda root: (root / "stacks/php/slim.md").write_text("# Slim\n", encoding="utf-8")),
            ("[link]", append("core/modules.md", "[x](missing.md)")),
            ("[shape]", append("stacks/go/guide.md", "## Extra")),
            ("[shape]", lambda root: (root / "stacks/go/enforcement.md").unlink()),
            ("[index]", lambda root: shutil.copytree(root / "stacks/go", root / "stacks/zz-unlisted")),
            ("[shape]", lambda root: shutil.copy(SKILL.parent.parent / "stack-template" / "guide.md", root / "stacks/go/guide.md")),
            ("[orphan]", lambda root: (root / "core/notes.md").write_text("# Notes\n", encoding="utf-8")),
            ("[length]", append("SKILL.md", "\n" * 100)),
        ]
        for rule, plant in mistakes:
            with self.subTest(rule), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp).resolve() / SKILL.name
                shutil.copytree(SKILL, root)
                plant(root)
                self.assertTrue(any(v.startswith(rule) for v in violations(root)), violations(root))


if __name__ == "__main__":
    unittest.main()
