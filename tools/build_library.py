"""Build the library pages: every textbook model the pinned latris ships, as a report and an explorer.

The library is latris's replications (``latris.operations.library``): well-known models from the
literature, each with its source and the results it must reproduce. For each one this script

1. starts a project from it in a temp dir (``library.new_project``: built, analysed, and each check's
   expected value compared with what Latris computed),
2. renders, with the app's ``latris_present`` (skipped, with a warning, when it isn't installed):

   - ``<out>/<id>/report.html``   the hosted report page
   - ``<out>/<id>/explorer.html`` the interactive explorer, where the model type has one

3. writes ``<out>/library.json``: each model's catalogue entry, its checks (claim, the original's value,
   Latris's, basis, where in the source, who compared it with the source) and its pages.

latris.app/library/ renders library.json. No stories: the checks are the point, and AI costs per rebuild.
A latris from before the library has nothing to build: the script says so, writes nothing and exits 0.

Usage:
    python tools/build_library.py --out dist-library            # every model
    python tools/build_library.py --models asia sir-epidemic    # some
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import tempfile
import traceback
from dataclasses import asdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent

os.environ.setdefault("GIT_AUTHOR_NAME", "latris-examples")
os.environ.setdefault("GIT_AUTHOR_EMAIL", "examples@latris.app")
os.environ.setdefault("GIT_COMMITTER_NAME", "latris-examples")
os.environ.setdefault("GIT_COMMITTER_EMAIL", "examples@latris.app")

CATALOGUE = ("id", "title", "model_type", "question", "summary", "citation", "doi", "url", "notes")
CHECK = ("claim", "expected", "actual", "passed", "basis", "where", "checked")


def have_present() -> bool:
    try:
        import latris_present  # noqa: F401
        return True
    except ImportError:
        return False


def render_report(root: Path, title: str, out: Path) -> None:
    from latris_present import report_page

    rendered = report_page.render_checkout(root, pack="publication")
    html = report_page.build_page(rendered, title=title, expires_at=None, saved=True)
    (out / "report.html").write_text(html, encoding="utf-8")


def render_explorer(root: Path, model_type: str, title: str, out: Path) -> bool:
    from latris.repo.layout import ProjectPaths
    from latris_present.explorer import operations as ops
    from latris_present.exporters import explorer_html

    try:
        doc, _ = ops.create_explorer(name="Library", model_type=model_type, root=root)
        ops.update_explorer(doc.id, title=title, intro="", root=root)
    except Exception as exc:  # noqa: BLE001 — not every model type has an explorer yet
        print(f"    explorer skipped ({model_type}): {exc}")
        return False
    (out / "explorer.html").write_text(explorer_html.render(ProjectPaths(root), doc.id), encoding="utf-8")
    return True


def build_one(entry, work: Path, dist: Path, present: bool) -> dict:
    from latris.operations import library

    print(f"[{entry.id}] {entry.title}")
    loaded = library.new_project(entry.id, work / entry.id)
    model = {k: asdict(entry)[k] for k in CATALOGUE}
    model["checked"] = entry.checked
    model["reproduced"] = sum(o.passed for o in loaded.outcomes)
    model["checks"] = [{k: getattr(o, k) for k in CHECK} for o in loaded.outcomes]
    model["artifacts"] = {}
    if not loaded.passed:
        print(f"    {len(loaded.outcomes) - model['reproduced']} check(s) differ from the original")
    if present:
        out = dist / entry.id
        out.mkdir(parents=True, exist_ok=True)
        render_report(work / entry.id, entry.title, out)
        model["artifacts"]["report"] = f"{entry.id}/report.html"
        if render_explorer(work / entry.id, entry.model_type, entry.title, out):
            model["artifacts"]["explorer"] = f"{entry.id}/explorer.html"
    return model


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--models", nargs="*", help="only these ids")
    ap.add_argument("--out", default=str(REPO / "dist-library"))
    ap.add_argument("--keep-work", action="store_true")
    args = ap.parse_args()

    try:
        from latris import __version__
        from latris.operations.library import list_library
    except ImportError:
        print("This latris has no library (it arrived after 0.20.0): nothing to build.")
        return 0

    present = have_present()
    if not present:
        print("WARNING: latris_present not installed — building models but rendering nothing.")
    dist = Path(args.out)
    if dist.exists():
        shutil.rmtree(dist)
    dist.mkdir(parents=True)
    work = Path(tempfile.mkdtemp(prefix="latris-library-"))

    entries = [e for e in list_library() if not args.models or e.id in args.models]
    models, failures = [], []
    try:
        for entry in entries:
            try:
                models.append(build_one(entry, work, dist, present))
            except Exception:  # noqa: BLE001 — one bad model shouldn't hide the rest
                failures.append(entry.id)
                print(f"[{entry.id}] FAILED")
                traceback.print_exc()
    finally:
        if args.keep_work:
            print(f"work dir kept: {work}")
        else:
            shutil.rmtree(work, ignore_errors=True)

    index = {"generated_by": "latris-examples tools/build_library.py", "latris_version": __version__,
             "models": models}
    (dist / "library.json").write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nlibrary.json: {len(models)} model(s)" + (f", {len(failures)} FAILED: {failures}" if failures else ""))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
