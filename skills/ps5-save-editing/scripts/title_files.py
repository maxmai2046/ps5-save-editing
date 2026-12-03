#!/usr/bin/env python3
"""Back up and verify an explicitly selected PS5 title, or count confirmed file sends."""
import argparse
from collections import defaultdict
import ctypes
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import tempfile

BLOCK = 1024 * 1024
TITLE = re.compile(r"PPSA[0-9]{5}")
SHA = re.compile(r"[0-9a-fA-F]{64}")


def digest(stream, remaining=None):
    sha = hashlib.sha256()
    while remaining is None or remaining > 0:
        block = stream.read(BLOCK if remaining is None else min(BLOCK, remaining))
        if not block:
            break
        sha.update(block)
        if remaining is not None:
            remaining -= len(block)
    return sha.hexdigest()


def title_manifest(path):
    raw = path.read_bytes()
    data = json.loads(raw)
    entry = int(data["entry_id"])
    files = {}
    folded = set()
    scopes = set()
    for row in data["files"]:
        logical, local = row["path"], row["file"]
        if not isinstance(logical, str) or not isinstance(local, str):
            raise ValueError("清单路径类型不受支持。")
        remote = PurePosixPath(logical)
        rendered = PurePosixPath(local)
        ids = [i for i, part in enumerate(remote.parts) if TITLE.fullmatch(part)]
        if (len(ids) != 1 or ".." in remote.parts or ".." in rendered.parts
                or "\\" in logical or "\\" in local):
            raise ValueError("清单中的游戏路径不明确。")
        i = ids[0]
        scopes.add(remote.parts[:i + 1])
        rel = "/".join(remote.parts[i + 1:])
        if not rel or not (local == rel or local == remote.name
                           or local.endswith("/" + remote.parts[i] + "/" + rel)):
            raise ValueError("清单文件名与主机上的相对路径不一致。")
        size, sha = row["size"], row["sha256"]
        if (rel.casefold() in folded or type(size) is not int or size < 0
                or not isinstance(sha, str) or not SHA.fullmatch(sha)):
            raise ValueError("清单含重复项目、无效大小或缺失的 SHA-256。")
        files[rel] = (size, sha.lower(), logical)
        folded.add(rel.casefold())
    if not files or len(scopes) != 1:
        raise ValueError("请选择原用户的一份完整游戏条目清单。")
    title = scopes.pop()[-1]
    return title, entry, files, raw


def check_tree(root, files):
    children = defaultdict(set)
    for name in files:
        item = PurePosixPath(name)
        while item.parts:
            children[item.parent].add(item.name)
            item = item.parent
    for parent in sorted(children, key=lambda p: len(p.parts)):
        folder = root / parent
        if folder.is_symlink() or not folder.is_dir():
            raise ValueError("游戏文件夹缺失或含有符号链接。")
        actual = {p.name for p in folder.iterdir()} - {".DS_Store"}
        if actual != children[parent]:
            raise ValueError("目录内游戏文件与清单不一致，请核对额外或缺少的档位。")


def verify(root, model, changed=()):
    title, _, files, _ = model
    changed = set(changed)
    if root.name != title or changed - files.keys():
        raise ValueError("所选目录或待替换的相对文件名与原清单不符。")
    check_tree(root, files)
    size_total = 0
    for name, (size, sha, _) in files.items():
        path = root / name
        if path.is_symlink() or not path.is_file():
            raise ValueError("清单中的存档必须是普通文件。")
        with path.open("rb") as stream:
            header = stream.read(4)
            stream.seek(0)
            checksum = digest(stream)
            length = stream.tell()
        if name in changed:
            if checksum == sha or header != b"GFP5":
                raise ValueError("指定替换的存档没有变更或缺少加密容器的文件头。")
        elif length != size or checksum != sha:
            raise ValueError("发现未经指定的差异或不完整的备份。")
        size_total += length
    return {"title": title, "files": len(files), "bytes": size_total, "changed": len(changed)}


def backup(args):
    model = title_manifest(args.manifest)
    title, _, files, raw = model
    verify(args.folder, model)
    dest = args.output
    if os.path.lexists(dest) or dest.resolve().is_relative_to(args.folder.resolve()):
        raise ValueError("请选择位于游戏目录外、尚不存在的备份位置。")
    with tempfile.TemporaryDirectory(dir=dest.parent) as space:
        stage = Path(space) / "backup"
        saved = stage / title
        saved.mkdir(parents=True)
        for rel in files:
            target = saved / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(args.folder / rel, target)
        (stage / "manifest.json").write_bytes(raw)
        report = verify(saved, title_manifest(stage / "manifest.json"))
        # On macOS publish the fully verified directory without clobbering a racing writer.
        rename_new = ctypes.CDLL(None, use_errno=True).renamex_np
        rename_new.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_uint]
        rename_new.restype = ctypes.c_int
        if rename_new(os.fsencode(stage), os.fsencode(dest), 4):
            raise OSError(ctypes.get_errno(), "备份目录无法安全创建")
    return report


def log_key(path):
    return hashlib.sha256(os.fsencode(path.resolve())).hexdigest()


def mark(args):
    state = {"log": log_key(args.log), "identity": None, "bytes": 0, "sha256": None}
    if args.log.is_file():
        with args.log.open("rb") as stream:
            st = os.fstat(stream.fileno())
            state.update(identity=[st.st_dev, st.st_ino], bytes=st.st_size,
                         sha256=digest(stream, st.st_size))
    with args.output.open("x") as out:
        json.dump(state, out)
    return {"marked": True}


def receipt(args):
    mark_data = json.loads(args.mark.read_bytes())
    if mark_data["log"] != log_key(args.log):
        raise ValueError("起点记录与所选传输日志不匹配。")
    wanted, titles = {}, {}
    for selected in args.manifest:
        title, entry, files, _ = title_manifest(selected)
        if entry in titles or title in titles.values():
            raise ValueError("请为本次选中的每款游戏传入一份不同的清单。")
        titles[entry] = title
        wanted.update({(entry, logical): size for size, _, logical in files.values()})
    starts = re.compile(r"\[tcp\] source listening\b", re.I)
    requested = re.compile(r"\[data\] GFP5 id=(\d+) type=\d+ path=(.+) size=(\d+)$")
    completed = re.compile(r"\[data\] GFP5 file complete id=(\d+) bytes=(\d+)$")
    sent, pending = set(), {}
    active = False
    problem = None
    with args.log.open("rb") as stream:
        st = os.fstat(stream.fileno())
        old_size = mark_data["bytes"]
        if (mark_data["identity"] == [st.st_dev, st.st_ino] and old_size <= st.st_size
                and digest(stream, old_size) == mark_data["sha256"]):
            stream.seek(old_size)
        else:
            stream.seek(0)
        for line in stream:
            text = line.decode("utf-8", errors="replace").strip()
            if starts.search(text):
                active = True
                sent.clear()
                pending.clear()
                problem = None
                continue
            if not active:
                continue
            event = requested.search(text)
            if event:
                key = (int(event[1]), event[2])
                if wanted.get(key) != int(event[3]):
                    problem = "本次日志出现了清单以外的文件或不同的大小。"
                sent.discard(key)
                pending[key[0]] = key
                continue
            event = completed.search(text)
            if event:
                key = pending.pop(int(event[1]), None)
                if key not in wanted or wanted[key] != int(event[2]):
                    problem = "文件结束记录与实际请求的文件不匹配。"
                else:
                    sent.add(key)
    if problem:
        raise ValueError(problem)
    result = [{"title": title, "files_sent": sum(k[0] == entry for k in sent),
               "files_expected": sum(k[0] == entry for k in wanted),
               "bytes_sent": sum(wanted[k] for k in sent if k[0] == entry)}
              for entry, title in titles.items()]
    return {"session_seen": active, "all_files_sent": active and not pending and sent == wanted.keys(),
            "titles": result}


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("backup", "verify"):
        sub = commands.add_parser(action)
        sub.add_argument("--manifest", required=True, type=Path)
        sub.add_argument("--folder", required=True, type=Path, help="单款游戏的 PPSA 目录")
        if action == "backup":
            sub.add_argument("--output", required=True, type=Path)
        else:
            sub.add_argument("--changed", action="append", default=[], help="相对于游戏目录的文件名")
    sub = commands.add_parser("mark")
    sub.add_argument("--log", required=True, type=Path)
    sub.add_argument("--output", required=True, type=Path)
    sub = commands.add_parser("receipt")
    sub.add_argument("--log", required=True, type=Path)
    sub.add_argument("--mark", required=True, type=Path)
    sub.add_argument("--manifest", required=True, type=Path, action="append")
    args = parser.parse_args()
    try:
        if args.action == "verify":
            result = verify(args.folder, title_manifest(args.manifest), args.changed)
        else:
            result = {"mark": mark, "receipt": receipt, "backup": backup}[args.action](args)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if result.get("all_files_sent") is False:
            raise SystemExit(2)
    except ValueError as exc:
        parser.exit(1, f"{exc}\n")
    except (OSError, KeyError, TypeError, AttributeError):
        parser.exit(1, "无法核对所选文件。请检查清单格式、操作系统和读写位置。\n")


if __name__ == "__main__":
    main()
