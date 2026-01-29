# 公众号历史页采集步骤（手动获取参数）

目标：拿到历史页接口请求所需的关键参数（__biz、appmsg_token、Cookie）

## 步骤
1) 用浏览器打开任意一篇该公众号的文章（mp.weixin.qq.com 域名）
2) 打开开发者工具（F12）-> Network
3) 如果页面有“更多文章/查看历史消息”，点击它触发请求
4) 在 Network 里搜索 `profile_ext` 或 `getmsg`
5) 选中请求，查看 URL 与 Request Headers

## 你需要提供的值
- __biz：在请求 URL 参数中
- appmsg_token：在请求 URL 参数中
- Cookie：Request Headers 里的 Cookie 全量
- User-Agent：Request Headers 里的 User-Agent

## 交付方式（二选一）
A) 直接给我完整的请求 URL + Cookie + User-Agent
B) 复制该请求为 cURL（Copy as cURL），粘贴给我

## 备选方案（页面没有“更多文章”时）
1) 在文章 HTML 中找到 `__biz`（查看源代码或开发者工具搜索 `__biz`）
2) 在已登录的浏览器打开：
   `https://mp.weixin.qq.com/mp/profile_ext?action=home&__biz=你的__biz`
3) 打开 Network，刷新页面，找到 `profile_ext?action=getmsg` 请求
4) 按“你需要提供的值”获取参数

## 如果还是没有 getmsg
- 你仍然可以从 `profile_ext?action=home` 返回的 HTML 里解析出首屏 msg_list（约 10 条）
- 使用 CLI：
  `python -m oa2kb.cli history --biz 你的__biz --cookie "你的Cookie" --user-agent "你的UA"`
- 该模式只拿到首屏内容；要分页必须拿到 getmsg 参数

## 注意
- 这些参数可能会过期，后续需要刷新
- 建议使用你自己的账号登录，避免多人共享 Cookie
