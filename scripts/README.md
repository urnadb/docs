# 命名空间架构图

运行 `python3 scripts/render-namespace-diagrams.py` 生成四张 1600 × 900 架构图：

- `static/images/namespaces-architecture.{svg,png}`：四类命名空间总览。
- `static/images/table-architecture.{svg,png}`：Table 条件操作与跨表事务。
- `static/images/document-architecture.{svg,png}`：Document 对象操作与保存。
- `static/images/variant-architecture.{svg,png}`：Variant 类型约束与整数增减。

依赖 Python 3、`rsvg-convert`（librsvg）和中文字体。macOS 可使用系统的 PingFang SC，Linux 建议安装 Noto Sans CJK SC。SVG 可直接用矢量绘图工具编辑；重新运行脚本会覆盖这四组输出。

内容依据 `content/sdk/javascript-sdk.md`、`content/guide/architecture.md` 和 `content/guide/transaction.md`，样式沿用 `static/images/claim-architecture-v2.svg`。图示表达文档中公开的数据模型和调用关系，不表示服务端源码模块的具体划分。Claim 继续使用已有图。

维护时注意：

- Table 批量事务默认使用 MVCC，`serializable(true)` 启用 2PL。
- Document 的 `merge()`、`search()`、`has()`、`build()` 是客户端对象操作；持久化使用 `db.save()`。批量保存按各对象返回状态展示。
- Variant 首次写入确定类型；`incr()` 仅适用于数据库中已存在的 Integer 空间。
- Claim 协调锁状态，由持锁客户端访问业务资源。
