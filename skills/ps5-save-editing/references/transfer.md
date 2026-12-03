# 传输环境与文件校验

## Mac 端 Python 环境检查

每次从主机取档或回传前，先确认 GarlicTransfer 实际选中的 Python，将其绝对路径赋给 `backend_python`。macOS 版 v0.4.20 优先尝试应用内置解释器，再查两个 Homebrew 常用路径，最后查应用进程的 `PATH`。应用筛选时会检查 `cryptography`，取档还要用到 `psutil`。运行下列命令，看到解释器路径、版本及两个模块的版本后，再点击「查找 PlayStation」。[v0.4.20 解释器选择规则](https://github.com/earthonion/GarlicTransfer/blob/v0.4.20/electron/paths.cjs)

```sh
"$backend_python" -B - <<'PY'
import sys
print(sys.executable, sys.version.split()[0], flush=True)
if sys.version_info < (3, 10):
    raise SystemExit("GarlicTransfer v0.4.20 需要 Python 3.10 或更新版本")
import psutil
import cryptography
print("psutil", psutil.__version__, "cryptography", cryptography.__version__)
PY
```

如果出现 `ModuleNotFoundError: No module named 'psutil'`，先补齐环境。以下命令在工作项目目录运行。`python310plus` 是兼容版本 Python 的绝对路径，`requirements_file` 指向与已安装 GarlicTransfer 版本配套的 `requirements.txt`。已有项目独立环境时可直接使用其中的 Python 安装依赖。[v0.4.20 依赖清单](https://github.com/earthonion/GarlicTransfer/blob/v0.4.20/requirements.txt)

```sh
"$python310plus" -m venv .venv
.venv/bin/python -m pip install -r "$requirements_file"
```

完全退出应用，按该版本的启动方式重新打开，再确认它实际选中的解释器并重跑导入检查。仅在终端激活 `.venv` 仍可能被应用优先选择的内置或 Homebrew Python 覆盖。若两者不同，先处理解释器选择，保持 PS5 在主画面。

## 备份校验

以下命令在当前 Skill 目录运行。变量取自本次任务。`game_folder` 是所选游戏的 PPSA 目录，`original_manifest` 是对应的完整清单，`backup_dir` 是尚不存在的独立目录。保留 GarlicTransfer 对应的主机配置及传输元数据，用于恢复。

```sh
python3 -I -B scripts/title_files.py backup \
  --manifest "$original_manifest" --folder "$game_folder" --output "$backup_dir"
```

整款备份命令使用 macOS 接口。Windows 上可手动复制完整游戏目录和清单，再对备份副本运行 `verify`，核对每个文件的大小和 SHA-256。

## 回传前后

在「本地文件」把已核对的加密文件放回对应档位，刷新上传清单。先与原备份比对，每个预期改动的文件传一次 `--changed`。恢复原档时省略这个参数。再按新清单完整校验待发目录。

```sh
python3 -I -B scripts/title_files.py verify \
  --manifest "$backup_dir/manifest.json" --folder "$game_folder" --changed "$changed_file"
python3 -I -B scripts/title_files.py verify \
  --manifest "$refreshed_manifest" --folder "$game_folder"
```

如需按文件核对发送结果，在本次上传开始前用 `title_files.py mark` 标记日志起点，发送后用 `receipt` 对照刷新后的清单。各子命令的参数见 `--help`。
