# 传输环境与文件校验

## Mac 端 Python 环境检查

连接 PS5 前，按当前安装版本确认 GarlicTransfer 实际选中的解释器，将其路径赋给 `backend_python`。v0.4.20 要求 Python 3.10 及以上。用同一个解释器执行以下检查，退出成功后再连接。[解释器选择规则](https://github.com/earthonion/GarlicTransfer/blob/v0.4.20/electron/paths.cjs)

```sh
"$backend_python" -B -c 'import sys, psutil, cryptography; sys.exit(0 if sys.version_info >= (3, 10) else "需要 Python 3.10 或更新版本")'
```

缺少依赖时，用项目独立环境的 Python 执行 `-m pip install -r` 并传入该版本随附的 `requirements.txt`。重启应用，复核应用选中的解释器，再执行上面的检查。[v0.4.20 依赖清单](https://github.com/earthonion/GarlicTransfer/blob/v0.4.20/requirements.txt)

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
