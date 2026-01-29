# wechat-oa2kb

目标：读取“温馨”公众号文章（文字、图片、图表、链接），构建可检索的知识库，并支持接入 Coze 或 Dify 工作流。

## 目录结构
- docs/: 方案与流程文档
- tasks/: 任务文件（最新任务即当前工作入口）
- skills/: 问题与调整记录
- data/: 采集与处理产物（本地）
- src/: 代码

## 当前任务
- 参见 `tasks/task-01.md`

## 快速开始
1) 安装依赖
```bash
pip install -r requirements.txt
pip install -e .
```
2) 准备环境变量（不要把 token 写进代码仓库）
```bash
cp .env.example .env
```
2) 启用严格表格重建（可选，图表/表格图片 OCR）
```bash
pip install -r requirements-ocr.txt
```
3) 抓取与解析
```bash
python -m oa2kb.cli ingest --url https://mp.weixin.qq.com/s/BvS6320C-_A3cOa9dx8ACQ
```
支持 Excel/CSV 输入（字段：作者｜标题｜url）：
```bash
python -m oa2kb.cli ingest --input /path/to/urls.xlsx
```
4) 导出 Coze 数据集
```bash
python -m oa2kb.cli export-coze
python -m oa2kb.cli export-tables
```
5) 历史页（仅取首页 msg_list）
```bash
python -m oa2kb.cli history --biz MzIyMzA5NjEyMA== --cookie "<COOKIE>" --user-agent "<UA>"
```

## 输出说明
- `data/processed/articles.jsonl`: 文章级结构化数据
- `data/processed/chunks.jsonl`: 段落级文本块
- `data/processed/tables.jsonl`: 表格结构化数据
- `data/assets/images/`: 文中图片
- `data/assets/charts/`: 图表图片
