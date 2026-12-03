# GarlicTransfer 主机操作与文件核对

这里的菜单和日志示例对应开源客户端 GarlicTransfer 0.4.20，按实际安装版本的界面和清单操作。[上游源码](https://github.com/earthonion/GarlicTransfer) · [本版许可证](https://github.com/earthonion/GarlicTransfer/blob/v0.4.20/LICENSE) · [上游中文说明](https://github.com/earthonion/GarlicTransfer/blob/v0.4.20/README.zh-CN.md)

主机传输由 GarlicTransfer 执行。Skill 的文件助手按指定游戏的清单备份和校验文件，并从本次发送日志核对 Mac 发完了哪些文件。[title_files.py](../scripts/title_files.py)

## Mac 端 Python 环境检查

首次安装、更新 GarlicTransfer 或每次准备取档、回传时，先完成以下检查。PS5 先留在主画面。

1. **找出应用实际使用的解释器。** 按安装版本和启动方式核对。v0.4.20 的 macOS 版优先尝试内置 Python、`/opt/homebrew/bin/python3` 和 `/usr/local/bin/python3`，再查应用进程的 `PATH`。它筛选 Python 3.10 及以上并检查 `cryptography`，取档前还需自行检查 `psutil`。若没有候选通过筛选，应用会回退到 `python3`。[v0.4.20 的解释器选择逻辑](https://github.com/earthonion/GarlicTransfer/blob/v0.4.20/electron/paths.cjs)
2. **用该解释器做本地导入检查。** 将 `backend_python` 设为应用实际选中的解释器的绝对路径。下例适用于 v0.4.20。只有命令成功退出才开始连接 PS5。

   ```sh
   "$backend_python" -B -c 'import sys; print(sys.executable, sys.version.split()[0], flush=True); assert sys.version_info >= (3, 10), "Python 3.10+ required"; import psutil, cryptography'
   ```

3. **缺依赖时，补齐后复核。** 用兼容的 Python 在当前项目内创建或复用独立环境（例如 `.venv`），用该环境的 `python -m pip install -r` 安装当前 GarlicTransfer 版本的 `requirements.txt`。安装包可在应用资源目录找到这个清单，源码版用仓库根目录的清单。完全退出应用，再按该版本支持的方式从项目环境启动并复查第 1、2 步。v0.4.20 优先尝试部分绝对路径，终端激活 `.venv` 后仍须核对应用选中的路径。若实际解释器仍缺依赖，先处理好解释器选择，再重试取档。[v0.4.20 的依赖清单](https://github.com/earthonion/GarlicTransfer/blob/v0.4.20/requirements.txt)

## 从主机取档

使用已安装的 GarlicTransfer。需要安装时，从项目发行页确认来源及架构。这套流程使用目标 PS5 自带的「数据传输」，目标主机可用原厂系统。PS5Upload 是另一个项目。[GarlicTransfer 发行页](https://github.com/earthonion/GarlicTransfer/releases) · [PS5Upload 项目说明](https://github.com/phantomptr/ps5upload)

1. **取档前。** 告诉用户“现在是从你的 PS5 取到 Mac”。如果需要保留刚玩的进度，先在游戏里保存，等保存完成，用原存档用户回到 PS5 主画面并保持开机。Mac 和 PS5 接同一局域网。在 Mac 的「查找 PS5」选中这台传输主机（OFW）。已配对时，PS5 留在主画面即可。
2. **首次连接。** 按当前版本提供的账号或配对方式办理。只有 Mac 界面确实提供菜单配对且已提示等待 PS5 时，才让用户用手柄从主画面右上角进入「设置（设定）→ 系统（有些中文界面显示为主机）→ 系统软件 → 数据传输 → 继续」，选择 **GarlicTransfer Pairing**。PS5 在这一步可能提示“无法传输数据”，此时看 Mac 是否已确认配对。配对成功再回到 PS5 主画面。如果使用远程 GarlicWorker，先确认本次外发的用途及授权，设备授权由用户在 GarlicSaves 的页面完成。
3. **浏览和下载。** 在 Mac 的「PS5 → 电脑」用原用户筛选并选择目标游戏。只有 Mac 明确提示需要电源确认时，才告诉用户“现在短按这台来源 PS5 机身的电源键，听到第一声提示音就松开，然后看 Mac 是否继续读取”。如果 Mac 已能列出和下载存档，用户保持主机开机即可。[上游下载与按键说明](https://github.com/earthonion/GarlicTransfer/blob/v0.4.20/README.zh-CN.md#下载存档)
4. **告诉用户何时完成。** Mac 收到目标游戏的加密文件并核对清单后，报告游戏、档位或文件数和备份位置。需要继续取其他档时保持当前会话。界面提示与预期不同，先请用户提供提示文字或错误码，再决定下一步。

下载后从当前主机配置取得该游戏的加密目录和条目清单。此版本常见位置为 `Saves/<原用户>/<PPSA 游戏编号>/` 和 `Transfer-Metadata/<条目编号>/manifest.json`。以界面和清单核对对应关系。相同文件名可以出现在不同游戏、不同用户或不同档位。

## 做可恢复的整款备份

先将 `skill_dir` 设为当前 `SKILL.md` 实际所在的目录。其余变量指本次选中的真实路径。`game_folder` 须精确到单个 PPSA 游戏目录。为每个游戏准备独立、尚不存在的 `backup_dir`，其父目录在用户的工作位置。

```sh
python3 -I -B "$skill_dir/scripts/title_files.py" backup \
  --manifest "$original_manifest" --folder "$game_folder" --output "$backup_dir"
```

成功后 `backup_dir` 下有独立的 `manifest.json` 和原始 PPSA 目录。命令会重新读取备份核对每个文件，遇到缺失、额外游戏文件或内容不符会停止。保留 GarlicTransfer 中对应的主机配置，回传依赖这个配置里的传输元数据。记录总数和备份位置。如果 PS5 上已有比这份备份更新的进度，先补取该游戏的新档。

## 重新加密及回传

修改后的明文 ZIP 从第 1 步开始。已校验的原始加密容器或已经就绪的加密回传包从第 2 步核对。

1. 在 GarlicTransfer 的「加密 / 解密」载入已核对的修改 ZIP，核对游戏、档位和原用户。若使用远程服务，点击「保存并加密」前先说明用途。例如“要将《游戏名》的这个档位传回原账号，我需要把修改 ZIP 和关联的 PSN 账号 ID 发给 GarlicSaves。它负责重新加密，返回 PS5 可接收的存档容器。你同意为这次重新加密发送这些数据吗？”用实际游戏、档位和平台替换示例。已有明确同意覆盖这次重新加密时可继续，否则等用户答复。获得授权后用原账号 ID 保存并加密。出现同名结果时先核对任务和文件。
2. 用「本地文件」将新加密容器替换到原来那一项，让应用刷新上传元数据。在本机库中先对比原备份，再核验应用刷新的当前清单。多项改动可重复传 `--changed`。备份目录与待上传目录应独立。

   ```sh
   python3 -I -B "$skill_dir/scripts/title_files.py" verify \
     --manifest "$backup_dir/manifest.json" --folder "$game_folder" --changed "$changed_image"
   python3 -I -B "$skill_dir/scripts/title_files.py" verify \
     --manifest "$refreshed_manifest" --folder "$game_folder"
   ```
3. 在「电脑 → PS5」明确选择**原存档所属用户**，逐项勾选需要回传的完整游戏条目。上传队列应与用户本次选定的游戏相符。如果要核对发送日志，在点击「上传」前为本次操作建立起点。`transfer_log` 指当前主机配置的 `Transfer-Metadata/dt-source.log`，即使此时文件还不存在也可以记录起点。`mark_file` 是任务目录里的新文件。

   ```sh
   python3 -I -B "$skill_dir/scripts/title_files.py" mark \
     --log "$transfer_log" --output "$mark_file"
   ```
4. 点击「上传」。待 Mac 显示正在等主机，或日志显示发送服务已就绪，再给用户下面的主机操作。一次回传多款游戏时，逐款核对队列。

## 在 PS5 接收加密存档

1. **何时开始。** 确认 Mac 已经就绪，再告诉用户“现在是从 Mac 传回 PS5。待接收的是《游戏名》的已保存数据，请用原存档用户操作”。说明本次实际勾选的游戏，Mac 和 PS5 都保持开机。
2. **处理已有原档。** 若这次需要替换主机原档，先确认整款备份校验通过、用户明确同意替换、待发送的游戏和账号相符。然后才让用户从 PS5 主画面的「设置 → 已保存的数据和游戏/应用程序设定 → 已保存的数据（PS5）→ 从主机存储上传或删除 → 删除」选择本次游戏的**主机保存数据**。确认对象后再删除。若原档已删，直接进入接收步骤。
3. **用手柄开始接收。** 在 PS5 主画面右上角打开「设置（设定）→ 系统（或主机）→ 系统软件 → 数据传输 → 继续」。在来源列表选择 **GarlicTransfer**，核对目标游戏的“已保存的数据”，再选开始传输。若屏幕提示“按来源主机的电源键”，让用户留在当前画面等待 Mac 自动确认，接收存档的 PS5 保持开机。若列表没有该来源，先核实 Mac 是否还在等待，并请用户报告 PS5 画面。[上游回传与电源确认说明](https://github.com/earthonion/GarlicTransfer/blob/v0.4.20/README.zh-CN.md#上传存档)
4. **传输与读档验收。** PS5 可能自动重启。回到主画面后，短按手柄 PS 键打开控制中心，在「下载/上传」查看任务。主机显示完成后，用原用户打开游戏，载入指定档位并检查预期进度或数值。Mac 发完、主机收完和游戏能读档分别记录。只要缺少主机或游戏侧证据，就请用户回报该画面或结果。[PlayStation 官方进度说明](https://www.playstation.com/zh-hans-cn/support/hardware/transfer-games-saved-data-ps4-ps5/)

## 核对发送结果与读档

传入本次的起点与**每个已选游戏刷新后的条目清单**。只传一款时使用一个 `--manifest`。

```sh
python3 -I -B "$skill_dir/scripts/title_files.py" receipt \
  --log "$transfer_log" --mark "$mark_file" \
  --manifest "$first_refreshed_manifest" --manifest "$second_refreshed_manifest"
```

命令按当前会话中的文件请求、对应的发送结束记录和字节数逐一核对。退出码 0 表示预期文件全部发完，2 表示尚未取得完整记录，1 表示无法核对。已有传输若缺少起点，可根据可归属本次的日志和主机画面核对，无需为了生成记录重传。Mac 的界面可能仍停在「生成元数据」，同时实际文件已经发出。以当前会话和主机各自的证据说明进度。

在主机显示完成后，用原用户进入游戏、加载目标档位，核对一个用户选定的数值。回到主界面、网络连接断开或文件发完都不能单独证明游戏已经读档成功。

## 卡点与恢复

- **取档程序启动失败，缺少 psutil 或 cryptography。** 让 PS5 保持在主画面。按[Mac 端 Python 环境检查](#mac-端-python-环境检查)核对实际解释器，补齐依赖后重启复查。
- **主机搜不到来源或传输出错**。核对操作方向、所选用户、局域网和当前传输服务状态。根据错误区分尚未监听、主机未选来源、传了一部分、主机拒收。仅重试已定位且适合重试的步骤。请求用户提供屏幕提示或错误码就够了。
- **需要恢复原进度**。先验证备份清单与备份的 PPSA 目录。若主机上产生新进度，先保全它。按用户授权，将原始加密容器通过「本地文件」放回正确条目并刷新清单，用原始清单核对整款待发目录，再按上述流程回传。原始加密容器可以直接用于恢复。
