# 方案：公众号文章 -> 知识库

## 目标
- 读取公众号“温馨”文章（文字、图片、图表、链接）
- 结构化存储与版本化
- 构建可检索知识库，支持接入 Coze 或 Dify 工作流

## 数据来源（需确认）
1) 文章 URL 列表（CSV/JSON）
   - 最稳定、风险最低
2) 公众号历史页抓取（需 Cookie + User-Agent + biz id 等）
   - 需要登录态与反爬处理
3) 第三方聚合源
   - 可作为补充，但稳定性与合规性需评估

## 总体架构
1) 获取层（Fetch）
   - 拉取文章列表与详情页 HTML
   - 记录请求状态、时间、来源、etag/hash
2) 解析层（Parse）
   - 从 HTML 中抽取：标题、作者、时间、正文、图片、图表、超链接
   - 图表策略：
     - 若为 <img>/<svg>：直接保存
     - 若为 <canvas>/脚本渲染：使用无头浏览器渲染并截图
     - 严格重建：对图表/表格图片执行 OCR + 表格结构重建
3) 归一化层（Normalize）
   - 统一字段结构，保存 JSONL
   - 文本清洗、段落分块、元数据附加
4) 资产存储（Assets）
   - 图片/图表落地到 data/assets
   - 记录原始 URL 与本地路径映射
5) 索引与知识库（Index/KG）
   - 向量索引（FAISS/Qdrant）
   - 可选：BM25 混合检索
   - 以“文章/段落”为最小检索单元
6) 对外接口（Serve）
   - API：检索、查看原文与资产
   - 接入 Coze/Dify：通过接口或数据集导入

## 数据结构（建议）
- article:
  - id, title, author, publish_time, source_url, content_html, content_text
  - images: [{url, local_path, alt, width, height}]
  - charts: [{type, local_path, desc, source}]
  - links: [{text, url}]
  - meta: {hash, fetched_at, updated_at}
- chunk:
  - article_id, chunk_id, text, tokens, embeddings_ref, meta

## Coze / Dify 接入方式
- 方案 A：将解析后的 chunk 输出为标准数据集，使用平台导入功能
- 方案 B：自建检索 API，平台侧通过 HTTP 调用获取检索结果
- 方案 C：混合模式（平台自带 KB + 外部高质量检索）

## 严格表格重建（v1）
- 优先解析 HTML 表格
- 对图表/表格图片使用 OCR + 表格结构化引擎（如 PP-Structure）
- 输出统一的 table rows 结构，便于后续导入/检索

## 更新与增量
- 记录文章 hash / 更新时间
- 增量抓取：仅处理新文章或变更内容
- 失败重试与断点续跑

## 风险与合规
- 需要确认数据来源授权方式
- 访问频率与反爬策略需控制

## 下一步需要确认
- 是否能提供文章 URL 列表或抓取凭据
- 目标知识库平台与模型（本地/云）
- 部署环境（本机/服务器/容器）
