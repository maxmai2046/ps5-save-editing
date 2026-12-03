#!/usr/bin/env python3
"""List, export, replace or compare files in a local save ZIP, treating their contents as opaque."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import tempfile
import zipfile
import zlib


def checksum(stream):
    digest = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(chunk)
    return digest.hexdigest()


def file_hash(stream):
    stream.seek(0)
    value = checksum(stream)
    stream.seek(0)
    return value


def check_current(path, stream, fingerprint):
    if (not os.path.samestat(path.stat(), os.fstat(stream.fileno()))
            or file_hash(stream) != fingerprint):
        raise ValueError("核对过程中输入文件已变化，请重新检查。")


def members(archive):
    indexed = {}
    for item in archive.infolist():
        name = item.filename
        parts = (name[:-1] if item.is_dir() else name).split("/")
        mode = stat.S_IFMT(item.external_attr >> 16)
        if (name in indexed or name != item.orig_filename or "\\" in name or ":" in parts[0]
                or any(p in ("", ".", "..") for p in parts) or item.flag_bits & 1
                or mode not in (0, stat.S_IFREG, stat.S_IFDIR)):
            raise ValueError("ZIP 含重复、不明确、加密或特殊类型的成员，无法核对。")
        indexed[name] = item
    return indexed


def selected(items, name):
    item = items.get(name)
    if item is None or item.is_dir():
        raise ValueError("请指定 ZIP 中一个完整的文件成员名。")
    return item


def member_hash(archive, item):
    with archive.open(item) as stream:
        return checksum(stream)


def compare(original, items, candidate, expected_changes, replacement_hash=None):
    other = members(candidate)
    if items.keys() != other.keys():
        raise ValueError("两个 ZIP 的成员名单不同。")
    for name in expected_changes:
        selected(items, name)
    changed = []
    for name, item in items.items():
        before = member_hash(original, item)
        after = member_hash(candidate, other[name])
        if before != after:
            if name not in expected_changes:
                raise ValueError(f"出现未指定的内容变更：{name}")
            changed.append(name)
        if replacement_hash is not None and name in expected_changes and after != replacement_hash:
            raise ValueError("重新打开 ZIP 时，目标成员与指定的替换文件不一致。")
    if set(changed) != expected_changes:
        raise ValueError("指定为已修改的成员中，有文件的内容与原件相同。")
    return {"changed_members": changed, "other_members_verified": len(items) - len(changed),
            "order_preserved": list(items) == list(other),
            "comment_preserved": original.comment == candidate.comment}


def make_copy(original, items, name, replacement, target):
    with zipfile.ZipFile(target, "x") as output:
        output.comment = original.comment
        for member, source_info in items.items():
            info = copy.copy(source_info)
            if member == name:
                info.file_size = os.fstat(replacement.fileno()).st_size
                with output.open(info, "w") as dest:
                    shutil.copyfileobj(replacement, dest)
            else:
                with original.open(source_info) as source, output.open(info, "w") as dest:
                    shutil.copyfileobj(source, dest)


def run(args):
    with args.archive.open("rb") as source, zipfile.ZipFile(source) as original:
        package_sha = file_hash(source)
        if args.expect and package_sha != args.expect.lower():
            raise ValueError("原 ZIP 的 SHA-256 与预期不符，请重新检查档位。")
        items = members(original)
        if args.action == "list":
            listing = [{"member": name, "bytes": item.file_size, "directory": item.is_dir()}
                       for name, item in items.items()]
            check_current(args.archive, source, package_sha)
            return {"package_sha256": package_sha, "members": listing}
        if args.action == "verify":
            with args.candidate.open("rb") as current, zipfile.ZipFile(current) as candidate:
                candidate_sha = file_hash(current)
                report = compare(original, items, candidate, set(args.changed))
                check_current(args.candidate, current, candidate_sha)
                check_current(args.archive, source, package_sha)
                return {"package_sha256": candidate_sha, **report}

        item = selected(items, args.member)
        if args.action == "inspect":
            entry_sha = member_hash(original, item)
            check_current(args.archive, source, package_sha)
            return {"package_sha256": package_sha, "member": item.filename,
                    "bytes": item.file_size, "member_sha256": entry_sha}
        if os.path.lexists(args.output):
            raise ValueError("输出已存在，请选择新的路径。")
        with tempfile.TemporaryDirectory(dir=args.output.parent) as staging:
            staged = Path(staging) / "result"
            if args.action == "extract":
                with original.open(item) as payload, staged.open("xb") as dest:
                    shutil.copyfileobj(payload, dest)
                with staged.open("rb") as copied:
                    exported_sha = checksum(copied)
                if exported_sha != member_hash(original, item):
                    raise ValueError("导出文件与 ZIP 内的原始成员不一致。")
                result = {"package_sha256": package_sha, "member": item.filename,
                          "member_sha256": exported_sha, "bytes": item.file_size}
            else:
                if not args.replacement.is_file():
                    raise ValueError("请选择独立编辑器另存的普通文件。")
                with args.replacement.open("rb") as replacement:
                    updated_sha = file_hash(replacement)
                    make_copy(original, items, item.filename, replacement, staged)
                    with zipfile.ZipFile(staged) as candidate:
                        report = compare(original, items, candidate, {item.filename}, updated_sha)
                    if not report["order_preserved"] or not report["comment_preserved"]:
                        raise ValueError("另存的 ZIP 成员顺序或包注释发生变化。")
                    check_current(args.replacement, replacement, updated_sha)
                with staged.open("rb") as saved:
                    result = {"package_sha256": checksum(saved), **report}
            check_current(args.archive, source, package_sha)
            staged.chmod(0o600)
            os.link(staged, args.output)
            return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    actions = {"list": "列出成员及原包指纹", "inspect": "核对一个成员的大小和指纹",
               "extract": "将一个成员导出为新文件", "replace": "将已编辑的成员装入新 ZIP",
               "verify": "比较两个 ZIP 的成员内容"}
    for action, help_text in actions.items():
        sub = commands.add_parser(action, help=help_text)
        sub.add_argument("archive", type=Path, help="原始 ZIP")
        sub.add_argument("--expect", required=action == "replace", metavar="SHA256",
                         help="先前核对的原始 ZIP 的 SHA-256")
        if action in ("inspect", "extract", "replace"):
            sub.add_argument("--member", required=True)
        if action in ("extract", "replace"):
            sub.add_argument("--output", type=Path, required=True, help="尚不存在的输出文件")
        if action == "replace":
            sub.add_argument("--replacement", type=Path, required=True)
        if action == "verify":
            sub.add_argument("candidate", type=Path, help="另存后的 ZIP")
            sub.add_argument("--changed", action="append", default=[], metavar="MEMBER",
                             help="预期内容确实改变的成员，可重复提供")
    try:
        print(json.dumps(run(parser.parse_args()), ensure_ascii=False, indent=2))
    except (ValueError, OSError, EOFError, RuntimeError, zipfile.BadZipFile,
            zipfile.LargeZipFile, zlib.error) as exc:
        parser.exit(1, f"无法完成 ZIP 操作。{exc}\n")


if __name__ == "__main__":
    main()
