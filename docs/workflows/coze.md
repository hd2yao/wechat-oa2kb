# Coze 接入说明（v1）

## 方式一：手动导入数据集
- 使用 `python -m oa2kb.cli export-coze` 生成文本数据集
- 使用 `python -m oa2kb.cli export-tables` 生成表格数据集
- 在 Coze 控制台手动导入

## 方式二：API 自动导入（待补充）
- 需要 Coze API Key（个人访问令牌 PAT）
- 需要确认知识库 API 的导入格式与权限范围

## Coze.cn 获取 API Key（PAT）
- 入口：`https://www.coze.cn/open/oauth/pats`
- 创建新令牌时选择名称、过期时间、权限范围
- 令牌只显示一次，请保存

## 基础 API 地址（国内版）
- base_url: `https://api.coze.cn`

## 数据格式（当前导出）
- 文本数据：`data/exports/coze_text.jsonl`
- 表格数据：`data/exports/coze_tables.jsonl`

字段说明：
- title: 文章标题
- text/table: 段落文本或表格 rows
- source_url: 文章链接
- metadata: article_id / chunk_id / table_id
