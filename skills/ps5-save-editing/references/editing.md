# 用通用脚本处理已解密的存档 ZIP

`scripts/edit_slot.py` 按 ZIP 内的完整文件名操作。它可以列出成员、计算 SHA-256、导出某个成员，或把独立编辑器另存的文件装进新 ZIP。游戏字段、数值范围和编辑后的数值由适配目标游戏的独立编辑器读取。保存时间、游戏版本和档位要从本次任务核对。

## 选取并导出一个成员

先将 `skill_dir` 设为当前 `SKILL.md` 实际所在的目录。以下命令从任意目录运行。`original_zip` 是当前选定的原包。先用 `list` 取得包指纹 `package_sha256` 和完整成员名 `member`。`inspect` 只返回该文件的大小与指纹。需要把单个文件交给独立编辑器时，再用 `extract` 导出到新的 `extracted_file`。

```sh
python3 -I -B "$skill_dir/scripts/edit_slot.py" list "$original_zip"
python3 -I -B "$skill_dir/scripts/edit_slot.py" inspect "$original_zip" --member "$member"
python3 -I -B "$skill_dir/scripts/edit_slot.py" extract "$original_zip" \
  --expect "$package_sha256" --member "$member" --output "$extracted_file"
```

如果使用的编辑器直接接收和返回整包，可跳到最后一节。只查询可改数值时，用独立编辑器只读打开目标档位即可。涉及第三方上传时，先按 Skill 入口中的约定说明用途并取得同意。

## 将编辑好的文件装进新 ZIP

在独立编辑器里把修改存为另一个文件 `edited_file`，重新打开并核对选定数值。`replace` 把这个文件放回原成员名，在尚不存在的 `new_zip` 另存整包。它核对原包指纹、输出成员的字节、其余成员的 SHA-256、成员顺序及包注释。

```sh
python3 -I -B "$skill_dir/scripts/edit_slot.py" replace "$original_zip" \
  --expect "$package_sha256" --member "$member" \
  --replacement "$edited_file" --output "$new_zip"
```

## 对比独立编辑器返回的完整 ZIP

`verify` 核对两个包的成员名单和每个成员的内容。每个预期确实发生内容变化的成员传一次 `--changed`。省略时表示预期所有成员内容相同。压缩方式发生变化也可比较，成员顺序和 ZIP 注释是否保留会另行报告。

```sh
python3 -I -B "$skill_dir/scripts/edit_slot.py" verify "$original_zip" "$new_zip" \
  --expect "$package_sha256" --changed "$member"
```

如果发现额外变动，先核实其原因及是否属于用户本次的修改范围。确认游戏内数值和文件内容后，按本次需要准备重新加密与回传。[回传流程](transfer.md)
