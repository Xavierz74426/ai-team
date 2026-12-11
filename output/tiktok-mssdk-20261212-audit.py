#!/usr/bin/env python3
"""Read-only ZIP/source inventory. Never imports or executes inspected code."""

import argparse
import ast
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys
from zipfile import ZipFile


ARCHIVES = ("tiktok-code.zip", "tiktok-restore/tiktok-code.zip")
TARGETS = (
    "tiktok/bytedance/sign/ios/mssdk.py",
    "tiktok/bytedance/data/ios_req_data/mssdk.py",
    "tiktok/bytedance/client.py",
    "tiktok/bytedance/client_http.py",
    "tiktok/bytedance/proto/mssdk/MssdkCommon_pb2.py",
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inventory(repo):
    result = {
        "method": "ZIP reads, SHA-256, Python AST parsing; no target imports or execution",
        "python_version": sys.version.split()[0],
        "archives": {},
    }
    members = {}
    for relative in ARCHIVES:
        path = repo / relative
        raw = path.read_bytes()
        with ZipFile(path) as archive:
            infos = archive.infolist()
            names = [info.filename for info in infos]
            sources = {name: archive.read(name) for name in names if name.endswith(".py")}
            errors = []
            for name, source in sources.items():
                try:
                    ast.parse(source, filename=name)
                except SyntaxError as error:
                    # Do not print source lines or literal values.
                    errors.append({"member": name, "line": error.lineno, "reason": error.msg})
            members[relative] = sources
            result["archives"][relative] = {
                "bytes": len(raw),
                "sha256": digest(raw),
                "duplicate_member_names": sorted({name for name in names if names.count(name) > 1}),
                "python_source_count": len(sources),
                "python_ast_error_count": len(errors),
                "python_ast_errors": errors,
                "test_python_members": sorted(
                    name for name in sources
                    if PurePosixPath(name).name.startswith("test_")
                    or PurePosixPath(name).stem.endswith("_test")
                ),
                "target_source_sha256": {
                    name: digest(sources[name]) for name in TARGETS if name in sources
                },
            }
    old, selected = (members[name] for name in ARCHIVES)
    result["archive_comparison"] = {
        "changed_python_members": sorted(
            name for name in old.keys() & selected.keys() if old[name] != selected[name]
        ),
        "only_in_root_archive": sorted(old.keys() - selected.keys()),
        "only_in_selected_archive": sorted(selected.keys() - old.keys()),
    }
    log = repo / "tiktok-restore/LIVE-TEST.md"
    log_bytes = log.read_bytes()
    referenced_tests = sorted(set(re.findall(r"\btest_[A-Za-z0-9_]+\.py\b", log_bytes.decode("utf-8-sig"))))
    tracked_tests = {
        path.name for path in repo.rglob("test_*.py") if ".git" not in path.parts
    }
    selected_basenames = {PurePosixPath(name).name for name in selected}
    result["live_test_log"] = {
        "bytes": len(log_bytes),
        "sha256": digest(log_bytes),
        "referenced_test_files": referenced_tests,
        "referenced_test_file_count": len(referenced_tests),
        "references_missing_from_selected_archive_and_checkout": [
            name for name in referenced_tests
            if name not in selected_basenames and name not in tracked_tests
        ],
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(inventory(args.repo.resolve()), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
