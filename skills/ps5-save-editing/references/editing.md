# 处理解密 ZIP

在 Skill 目录中运行。先列出成员，记录原包的 SHA-256 和目标文件的完整成员名。如果编辑器支持整包另存，直接交给编辑器处理副本，再运行最后的 `verify`。

```sh
python3 -I -B scripts/edit_slot.py list "$original_zip"
python3 -I -B scripts/edit_slot.py extract "$original_zip" \
  --expect "$package_sha256" --member "$member" --output "$extracted_file"
```

用适配的游戏编辑器另存并回读选定数值，再把编辑好的成员装入新的 ZIP。输出路径应尚不存在。

```sh
python3 -I -B scripts/edit_slot.py replace "$original_zip" \
  --expect "$package_sha256" --member "$member" --replacement "$edited_file" --output "$new_zip"
python3 -I -B scripts/edit_slot.py verify "$original_zip" "$new_zip" \
  --expect "$package_sha256" --changed "$member"
```

每个预期变化的成员传一次 `--changed`。如有额外变化，查清原因后再准备回传。
