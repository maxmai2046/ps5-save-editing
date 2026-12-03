# PS5 存档修改 · ps5-save-editing

一个帮你备份、检查和修改自己 PS5 原生游戏存档的 Agent Skill。可以从 PS5、已导出的加密备份或已解密的 ZIP 接手，也可以只做备份、恢复或回传。

| 你想做什么 | Skill 会怎么处理 |
| --- | --- |
| 备份或恢复原档 | 用 GarlicTransfer 导出或回传。按游戏备份完整存档，用大小和 SHA-256 核对文件。 |
| 看这个档位能改什么 | 先核对游戏版本和档位，再用匹配的独立编辑器只读检查可写项目。 |
| 修改选定的数值 | 保留原始存档，编辑副本并回读。附带脚本可以提取或替换 ZIP 中的指定文件，并核对其余文件的内容。 |
| 把修改版传回 PS5 | 按原用户重新加密并回传。分别核对电脑发完、PS5 接收完成和游戏实际读档。 |

备份、ZIP 处理和回传流程可以跨游戏复用。游戏数值取决于编辑器对游戏、版本和存档格式的支持。仓库附有 [《GTA 6》剧情存档参考](skills/ps5-save-editing/references/gta6-edit-cases.md)，实际可改项目以当前档位为准。

## 安装

需要 Node.js 22.20 或更新版本，以及支持 Agent Skills 的客户端。在你的项目目录运行以下命令，在提示中选择当前使用的 Agent。需要将技能安装为该 Agent 的全局技能时，加上 `-g`。

```bash
npx -y skills add hebron9922/ps5-save-editing --skill ps5-save-editing
```

### 复制给你的 Agent

> 请从 https://github.com/hebron9922/ps5-save-editing 安装 `ps5-save-editing` 技能。使用 `npx -y skills add hebron9922/ps5-save-editing --skill ps5-save-editing`，选择你当前使用的客户端。安装后确认能找到该技能的 `SKILL.md`，并告诉我如何调用。此次只安装技能。

## 使用示例

> 使用 `$ps5-save-editing`，帮我检查这份 PS5 剧情存档哪些数值可改。先只读检查游戏版本、档位和适配的编辑器，再列出可改项目。

调用名称的写法取决于客户端，也可以直接在请求里写「使用 ps5-save-editing 技能」。

## 平台兼容性

Windows 和 macOS 都可以在支持 Agent Skills 的客户端安装这个 Skill。随附操作指南以 macOS 为例，Windows 上的主机导出和回传可参照 GarlicTransfer 的上游说明。[GarlicTransfer Windows 版](https://github.com/earthonion/GarlicTransfer/releases/tag/v0.4.20) · [上游操作说明](https://github.com/earthonion/GarlicTransfer/blob/v0.4.20/README.zh-CN.md)

随附脚本的整款备份命令 `title_files.py backup` 依赖 macOS。Windows 用户可以先通过 GarlicTransfer 导出，再手动保留该游戏的完整原始加密文件、清单和对应的主机配置。Windows 上的整套改档和回传流程尚未实测。

## 工具和数据

- **PS5 和 GarlicTransfer** 用于主机导出与回传。备份恢复时还要保留 GarlicTransfer 对应的主机配置和传输元数据。[操作指南](skills/ps5-save-editing/references/workflow.md) · [GarlicTransfer](https://github.com/earthonion/GarlicTransfer)
- **Python 3.9 或更新版本** 用于运行本仓库的文件校验和 ZIP 脚本。
- **适配的独立编辑器** 用于读写游戏内数值。根据目标游戏和版本单独准备。
- 涉及远程解密、重新加密或授权时，先说明服务、用途和要发送的数据范围，再征得存档持有人的同意。

## 许可与署名

仓库按 [GNU GPL v3.0](LICENSE) 发布。《GTA 6》剧情存档参考及目录按 Save Garage v1.41.1 的资料整理，是独立维护的修改版衍生资料。其作者署名和附加条款见 [Save Garage NOTICE](skills/ps5-save-editing/references/save-garage-license/NOTICE)。

Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)

[支持 Save Garage](https://savegarage.dev/support)
