---
title: 使用 SDK
type: docs
next: sdk/java-sdk
weight: 3
---

传统的关系型数据库使用 SQL 作为数据操作语言，业务层应用一般需要通过 JDBC 及其配套的数据库驱动来执行 SQL 与数据库通信。而 UrnaDB 数据库则采用基于 RESTful + JSON + 官方 SDK 来实现，这也是绝大多数现代分布式数据库的主流模式，为每种编程语言都提供对应的 SDK ，用户只需引入 SDK 即可使用。随着 SDK 的更新，客户端 API 也会同步升级，开发者无需额外学习 SQL 语言即可完成数据操作。SDK 的实现采用用户所在的编程语言编写，因此能够充分利用该语言生态下的静态类型系统和 IDE 工具链，实现更完善的编译期检查与智能提示，确保 SDK API 的正确使用。



下面是 UrnaDB 各语言 SDK 的整体架构设计图：

<img src="/images/urnadb-sdk.png" alt="urnadb-sdk" width="100%" />

> [!WARNING]
> 目前 UrnaDB 各语言的 SDK 均处于技术预览阶段，部分功能尚未完整实现，UrnaDB 服务端支持数据过期机制，但当前技术预览版本的 SDK 尚未提供相关功能的 API 支持。此外部分 API 的设计仍有进一步优化的空间，随着 UrnaDB 服务端的持续迭代，SDK 也将根据服务端功能的演进和实际使用需求，逐步完善现有 API 设计，并补充相应的功能接口。