## 简介

阿里小号服务即将下线。本项目用于辅助导出阿里小号短信并统计阿里小号绑定的平台，方便在阿里小号服务下线前手动解绑和数据备份。
功能：
1. **导出阿里小号短信**
2. **统计阿里小号绑定平台**

## 功能

### 1. 导出阿里小号短信

- **已 Root 设备**：直接备份 `/data/data/com.alicom.smartdail/databases/xiaohao` 数据库文件，通过 `sqlite3` 打开即可查看和导出短信记录。
- **未 Root 设备**：利用 `adb shell uiautomator dump` 循环滚动读取短信界面数据，模拟人工导出短信内容。
```bash
# adb连接手机
adb devices
# 打开阿里小号 App 的短信界面，并保持在首屏
python export_sms.py
# 脚本会自动循环滚动并抓取短信内容，导出到 conversation_list.csv
```

### 2. 统计阿里小号绑定的平台

- 解析导出的短信文本，统计各平台出现频率，并按从高到低排序展示绑定的平台清单。

```bash
# 修改脚本中的 input_file 指向你的短信导出文件
python stats_platforms.py
```
