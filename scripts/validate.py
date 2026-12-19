#!/usr/bin/env python3
"""Validate all skills, projections, relative links, scripts, and public hygiene in Dark Skill Forge."""

import json
import os
import py_compile
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib

try:
    import yaml
except ImportError:
    sys.exit("PyYAML is required: pip install pyyaml")

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", ".workbuddy", "dist", "node_modules", "__pycache__"}
TEXT_EXTS = (".md", ".yaml", ".yml", ".toml", ".sh", ".py", ".mjs", ".js", ".ts", ".tsx")
SECRET_PATTERNS = (
    (re.compile(r"/Users/"), "local macOS path '/Users/'"),
    (re.compile(r"ghp_[A-Za-z0-9]{20,}"), "GitHub personal access token"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS access key"),
    (re.compile(r"sk-[A-Za-z0-9]{20,}"), "API secret key"),
)


def discover_skills(repo: str) -> list[str]:
    found = []
    for entry in sorted(os.listdir(repo)):
        if entry in SKIP_DIRS or entry.startswith("."):
            continue
        full = os.path.join(repo, entry)
        if os.path.isdir(full) and os.path.isfile(os.path.join(full, "SKILL.md")):
            found.append(entry)
    return found


def strip_fenced_blocks(md: str) -> str:
    return re.sub(r"```.*?```", "", md, flags=re.S)


def main() -> int:
    errors: list[str] = []
    skills = discover_skills(REPO)
    if not skills:
        errors.append("No skill directories with SKILL.md found")

    for s in skills:
        sdir = os.path.join(REPO, s)
        skill_md = os.path.join(sdir, "SKILL.md")
        text = open(skill_md, encoding="utf-8").read()
        m = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
        if not m:
            errors.append(f"{s}/SKILL.md: missing YAML frontmatter")
            continue
        try:
            fm = yaml.safe_load(m.group(1)) or {}
        except Exception as exc:
            errors.append(f"{s}/SKILL.md: invalid YAML frontmatter: {exc}")
            continue
        if fm.get("name") != s:
            errors.append(f"{s}/SKILL.md: frontmatter name '{fm.get('name')}' != directory '{s}'")
        for req in ("description", "version", "author", "license"):
            if not fm.get(req):
                errors.append(f"{s}/SKILL.md: missing required frontmatter field '{req}'")

        # Check agents/ projections
        openai_yaml = os.path.join(sdir, "agents", "openai.yaml")
        if not os.path.isfile(openai_yaml):
            errors.append(f"{s}: missing agents/openai.yaml")
        else:
            try:
                oy = yaml.safe_load(open(openai_yaml, encoding="utf-8")) or {}
                if "interface" not in oy or not oy["interface"].get("display_name"):
                    errors.append(f"{s}/agents/openai.yaml: missing interface.display_name")
            except Exception as exc:
                errors.append(f"{s}/agents/openai.yaml: invalid YAML: {exc}")

        agents_dir = os.path.join(sdir, "agents")
        if os.path.isdir(agents_dir):
            for af in sorted(os.listdir(agents_dir)):
                if af.endswith(".toml"):
                    tp = os.path.join(agents_dir, af)
                    try:
                        with open(tp, "rb") as fh:
                            tomllib.load(fh)
                    except Exception as exc:
                        errors.append(f"{s}/agents/{af}: invalid TOML: {exc}")

        # Check _meta.json if present
        meta_path = os.path.join(sdir, "_meta.json")
        if os.path.isfile(meta_path):
            try:
                meta = json.load(open(meta_path, encoding="utf-8"))
                if meta.get("slug") != s:
                    errors.append(f"{s}/_meta.json: slug '{meta.get('slug')}' != '{s}'")
                if str(meta.get("version")) != str(fm.get("version")):
                    errors.append(
                        f"{s}/_meta.json: version '{meta.get('version')}' != SKILL.md '{fm.get('version')}'"
                    )
            except Exception as exc:
                errors.append(f"{s}/_meta.json: invalid JSON: {exc}")

    # Check relative links, scripts, and hygiene across repo
    md_count = 0
    script_count = 0
    has_node = shutil.which("node") is not None
    link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")

    with tempfile.TemporaryDirectory(prefix="dsf_pyc_") as tmpdir:
        for root, dirs, files in os.walk(REPO):
            dirs[:] = [d for d in sorted(dirs) if d not in SKIP_DIRS]
            for f in sorted(files):
                fp = os.path.join(root, f)
                rel_fp = os.path.relpath(fp, REPO)

                if f.endswith(TEXT_EXTS):
                    content = open(fp, encoding="utf-8").read()
                    # Avoid self-matching regex literals in scripts/validate.py
                    if rel_fp != os.path.join("scripts", "validate.py"):
                        for pat, label in SECRET_PATTERNS:
                            if pat.search(content):
                                errors.append(f"{rel_fp}: hygiene check hit ({label})")

                if f.endswith(".md"):
                    md_count += 1
                    cleaned = strip_fenced_blocks(open(fp, encoding="utf-8").read())
                    for target in link_re.findall(cleaned):
                        if target.startswith(("http://", "https://", "#", "mailto:")):
                            continue
                        rel = target.split("#", 1)[0]
                        if not rel:
                            continue
                        resolved = os.path.normpath(os.path.join(root, rel))
                        if not os.path.exists(resolved):
                            errors.append(f"{rel_fp}: broken relative link '{target}'")

                if f.endswith(".sh"):
                    script_count += 1
                    r = subprocess.run(["bash", "-n", fp], capture_output=True, text=True)
                    if r.returncode != 0:
                        errors.append(f"{rel_fp}: bash -n failed: {r.stderr.strip()}")
                elif f.endswith(".py"):
                    script_count += 1
                    try:
                        cfile = os.path.join(tmpdir, f"{script_count}.pyc")
                        py_compile.compile(fp, cfile=cfile, doraise=True)
                    except py_compile.PyCompileError as exc:
                        errors.append(f"{rel_fp}: py_compile failed: {exc}")
                elif f.endswith(".mjs") and has_node:
                    script_count += 1
                    r = subprocess.run(["node", "--check", fp], capture_output=True, text=True)
                    if r.returncode != 0:
                        errors.append(f"{rel_fp}: node --check failed: {r.stderr.strip()}")

    if errors:
        print("VALIDATION FAILED:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print(
        f"ALL CHECKS PASSED: {len(skills)} skills ({', '.join(skills)}), "
        f"{md_count} markdown files, {script_count} scripts verified."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
