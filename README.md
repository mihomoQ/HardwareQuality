# HardwareQuality

无广告的独立 AGPL-3.0 硬件质量体检脚本，覆盖虚拟化、OS、主板、CPU、GPU、内存、硬盘与性能评分检测，支持中英多语、80 列排版及 JSON 输出。

## 快速开始

```bash
bash <(curl -sL https://raw.githubusercontent.com/mihomoQ/HardwareQuality/main/hardware.sh)
```

## 常用参数

参数直接追加在命令后，例如 `... -F -E`：

| 参数 | 说明 |
| :--- | :--- |
| `-F` | 快速模式，跳过性能跑分 |
| `-V` | 深度模式，展示全部测试细节 |
| `-D` | 仅硬盘测试模式 |
| `-d <dir>` | 指定 `fio` 硬盘测试目录 |
| `-E` / `-l cn\|en` | 指定英文或中文输出 |
| `-f` | 显示完整硬件/IP 信息（默认脱敏） |
| `-p` | 隐私模式，不上传报告链接 |
| `-S <chapters>` | 跳过指定章节（如 `-S 46`） |
| `-j` / `-o <file>` | 输出 JSON 或导出结果到文件（`.ansi` / `.json` / 纯文本） |
| `-y` / `-n` | 自动安装依赖 / 跳过依赖检查 |

## 致谢与协议

- 本项目基于 [xykt/HardwareQuality](https://github.com/xykt/HardwareQuality) 的 **AGPLv3** 版本（`229e193`，2026-11-04）独立维护，保留原始提交历史，继续遵循 [GNU AGPLv3](LICENSE) 开源。
- 配套去广告版 NQ：[mihomoQ/NodeQuality](https://github.com/mihomoQ/NodeQuality) · [mihomoQ/IPQuality](https://github.com/mihomoQ/IPQuality) · [mihomoQ/NetQuality](https://github.com/mihomoQ/NetQuality)。
