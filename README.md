# PS5 存档修改 · ps5-save-editing

通过局域网把自己的 PS5 存档备份到电脑，逐个校验文件。需要改档时，用适配游戏版本的编辑器修改副本，回传后进入游戏核对结果。也可以从已有备份或解密 ZIP 开始。

**[打开完整图文操作指南](skills/ps5-save-editing/references/workflow.md)**，跟着电脑和 PS5 的界面截图完成首次配对、下载备份、修改副本和回传读档。Mac 用户请先做指南开头的 `psutil` 环境检查。

## 安装

在项目目录运行以下命令，选择当前使用的 Agent。安装器需要 Node.js 22.20 或更新版本。

```sh
npx -y skills add maxmai2046/ps5-save-editing --skill ps5-save-editing
```

**复制给 Agent 安装**

> 请从 GitHub 的 `maxmai2046/ps5-save-editing` 为当前客户端安装 `ps5-save-editing`，完成后确认能读取它的 SKILL.md。

**安装后的用法**

> 打开 GarlicTransfer，从我的 PS5 备份《GTA 6》剧情存档，校验后告诉我这个档位可改哪些项目。

## 平台兼容性

Windows 和 macOS 均可安装 Skill 和 GarlicTransfer。随附的文件脚本需要 Python 3.9+。Mac 连接主机前还要检查 GarlicTransfer 自己的 Python 环境。整款自动备份命令目前依赖 macOS。Windows 可手动复制后校验，完整回传流程尚未在 Windows 实机验证。[环境与校验命令](skills/ps5-save-editing/references/transfer.md) · [GarlicTransfer 下载](https://github.com/earthonion/GarlicTransfer/releases)

## 许可与署名

仓库按 [GPLv3](LICENSE) 发布。《GTA 6》[中文目录](docs/gta6-catalog.tsv)是基于 Save Garage v1.41.1 独立整理的衍生资料。[版权声明与附加条款](skills/ps5-save-editing/references/save-garage-license/NOTICE)

Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)

[支持 Save Garage](https://savegarage.dev/support)
