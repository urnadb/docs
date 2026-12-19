---
title: JavaScript SDK
type: docs
prev: sdk/java-sdk
weight: 2
---


每个编程语言版本的 SDK 都基于对应语言的语言特性进行实现，JavaScript 版本的 SDK 同样如此，完全基于 ES6 标准编写，充分利用 JavaScript 灵活的函数式编程能力。因此 UrnaDB JavaScript SDK 在 API 设计上采用 Lambda 函数式风格，将函数作为一等公民，使 API 更加简洁、灵活，并能够充分发挥 JavaScript 的语言特性，为熟悉 JavaScript 和函数式编程的开发者提供自然、友好的编程体验。


## 🚀 快速开始 

> [!TIP]
> 在 JavaScript 工程项目中使用 UrnaDB 数据库，只需引入 UrnaDB 提供的 SDK 依赖 npm 包即可开始使用，通常情况下 JavaScript 项目基于 Node.js 和 npm 构建，并采用标准的 npm 工程结构。

在你的计算机中首先配置好 Node.js 运行环境，再在需要使用到 UrnaDB 的项目下执行以下命令，即可安装 UrnaDB SDK依赖包到当前项目中：

```bash
npm install auula/urnadb-js-sdk
```

成功安装 urnadb-js-sdk 依赖包后，开发者只需从 urnadb-js-sdk 模块中导入 UrnaDB 对象，即可创建与远程 UrnaDB 服务器的连接，并通过 SDK 对数据库进行操作，示例代码如下：

```js
// 从 SDK 模块中导入 UrnaDB 对象
import UrnaDB from "urnadb-js-sdk";

// 通过 UrnaDB 静态方法创建 Server 连接对象
const db = UrnaDB.OpenConnection({
    host: "192.168.3.20",
    port: 2668,
    token: "connection-secret-token",
});
```

获取 UrnaDB 数据库连接实例对象后，开发者可以通过 db 连接对象访问 UrnaDB 数据库中不同命名空间所提供的数据模型，并通过对应的 API 对数据库进行操作。下面以查询当前 UrnaDB 数据库运行时状态数据为例，代码示例如下：

```js
// 打开连接远程数据库服务器
const db = UrnaDB.OpenConnection({
    host: "192.168.3.20",
    port: 2668,
    token: "connection-secret-token",
});

// 获取当前的数据库服务器运行状态
const info = await db.serverInfo();

// 远程数据库服务器指标
console.log(`键数量: ${info.keyCount}`);
console.log(`GC 状态: ${info.gcState} (0=初始, 1=执行中, 2=空闲)`);
console.log(`磁盘剩余: ${info.diskFreeSpace}`);
console.log(`磁盘已用: ${info.diskUsedSpace}`);
console.log(`磁盘总量: ${info.diskTotalSpace}`);
console.log(`磁盘使用率: ${info.diskUsagePercent}`);
console.log(`内存可用: ${info.memoryFree}`);
console.log(`内存总量: ${info.memoryTotal}`);
console.log(`数据库存储总量: ${info.totalSpaceUsed}`);
```

开发者在客户端可以通过以上的 API 示例，来获取服务器端数据库的指标数据。


## 🗺️ 命名空间总览

UrnaDB 提供 Table、Document、Variant 和 Claim 四类数据模型，分别用于结构化记录、对象文档、类型值和分布式锁。下图展示各模型的用途与 SDK 入口：

<img src="/images/namespaces-architecture.png" alt="UrnaDB 四类命名空间的数据模型与 SDK 访问入口总览" width="100%" />

## 📈 Table 命名空间

> [!TIP]
> Table 命名空间用于存储结构化数据，其数据组织方式与传统关系型数据库的 Schema 模型最为接近。为了降低开发者的学习和迁移成本，Table 命名空间的 SDK API 采用了与传统关系型数据库 ORM 框架相近的设计，使开发者能够以熟悉的方式完成数据的创建、查询、更新和删除操作。

<img src="/images/table-architecture.png" alt="Table 数据空间架构：客户端条件操作、服务端事务处理与跨表数据访问" width="100%" />

下面是一个创建一个名为 **users** 的 Table 命名空间 API 操作示例：

```javascript
test("should create table", async () => {
    // 创建一个名为 users 的命名空间
    const result = await db.createTable("users");
    // 如果创建成功 result.status 的值为 success
    assert.equal(result.status, "success");
});
```

向已有的名为 **users** 的 Table 命名空间中插入数值 API 操作示例：


```javascript
test("should insert row data into table", async () => {
    // 类似于 SQL 关系数据库中的 INSERT INTO 语句操作
    const result = await db.tables("users").put(rows => {
        rows
            .set("name", "Leon Ding")
            .set("age", 26)
            .set("address", address => {
                address
                    .put("🌍 nation", "China")
                    .put("🌆 city", "Shanghai")
                    .put("📧 zipcode", 2000001);
            })
            .set("hobbies", ["🏸️ badminton", "🎮 games", "🎵 music"]);
    });

    assert.equal(result.status, "success");
});
```

根据条件来实现数据记录更新，类似于关系数据库 SQL 的 UPDATE 语句，更新 API 操作示例如下：


```javascript
test("should update table row data", async () => {
    // 更新 name 值为 Leon Ding 的 age 和 address 字段
    const result = await db.tables("users").patch(patch => {
        patch
            .where(where => {
                where.eq("name", "Leon Ding");
            })
            .sets(sets => {
                sets
                    .put("age", 27)
                    .put("address", address => {
                        address
                            .put("🌆 city", "Shanghai")
                    })
            });
    });

    assert.equal(result.status, "success");
});
```

根据条件删除数据记录类似于 SQL 关系数据库中的 DELETE 语句，删除 API 操作示例如下：

```javascript
test("should delete table row data", async () => {
    // 删除 users 表中字段 name 值为 Leon Ding 的数据记录
    const result = await db.tables("users").delete(where => {
        where.eq("name", "Leon Ding");
    });

    assert.equal(result.status, "success");
});
```

根据条件查询数据记录似于 SQL 关系数据库中的 SELECT 语句，查询 API 操作示例如下：

```javascript
test("should query table row data", async () => {
    // 查询 users 表中的 name 字段为 Leon Ding 的数据记录
    const result = await db.tables("users").query(where => {
        where.eq("name", "Leon Ding");
    });

    assert.equal(result.status, "success");

    assert.equal(result.data[0].address["🌆 city"], "Shanghai");
});
```

> [!IMPORTANT]
> 在 UrnaDB 的 Table 命名空间提供了类似于关系型数据库 SQL 事务的操作机制，支持在同一个事务中对多个不同 Table 命名空间中的数据记录进行操作，并通过统一的事务提交确保这些操作作为一个整体完成。


下面是 UrnaDB 中的数据库事物处理 API 代码调用示例，该示例会对 **users** 表进行数据记录插入操作和对插入操作之后的 **address** 字段进行原子更新操作，代码示例如下：

```javascript

test("should build a transaction with multiple table", async () => {

    const db = UrnaDB.OpenConnection({
        host: "192.168.3.20",
        port: 2668,
        token: "connection-secret-token"
    });

    // 对多个 table 命名空间中存储的数据进行事物操作，示例如下：
    const result = await db.tables().transaction(txns => {
        txns
            // 默认不调用此方法，事物采用 MVCC 模式处理事物并发处理时序问题，
            // 使用并且调用 serializable 方法会将事物升级为 2PL 模式。
            .serializable(true)
            .put("users", rows => {
                rows
                    .set("name", "Leon Ding")
                    .set("age", 26)
                    .set("address", address => {
                        address
                            .put("🌍 nation", "China")
                            .put("🌆 city", "Shanghai")
                            .put("📧 zipcode", 200001);
                    })
                    .set("hobbies", ["🏸️ badminton", "🎮 games", "🎵 music"]);
            })
            .patch("users", patch => {
                patch
                    .where(where => {
                        where.eq("name", "Leon Ding");
                    })
                    .sets(sets => {
                        sets
                            .put("address", address => {
                                address
                                    .put("🌆 city", "Singapore");
                            })
                    });
            });
    });

    assert.equal(result.status, "success");
});
```

这段 UrnaDB SDK 代码在关系型数据库 SQL 中对应的是事务中的 INSERT 和 UPDATE 组合语句，并使用了可串行化隔离级别，该 SDK 代码对应的 SQL 语句示例如下：

```sql
BEGIN TRANSACTION ISOLATION LEVEL SERIALIZABLE;

INSERT INTO users (name, age, address, hobbies)
VALUES (
    'Leon Ding',
    26,
    '{"🌍 nation": "China", "🌆 city": "Shanghai", "📧 zipcode": 200001}',
    '["🏸️ badminton", "🎮 games", "🎵 music"]'
);

UPDATE users
SET address = jsonb_set(
    address,
    '{🌆 city}',
    '"Singapore"'
)
WHERE name = 'Leon Ding';

COMMIT;
```


## 📂 Document 命名空间

> [!TIP]
> Document 命名空间的结构类似 MongoDB 中的 Document 结构，其 Document 通常直接映射编程语言中的 class 的一条记录，OOP 面向对象编程中的对象可以直接映射为 Document 记录，类似于传统关系 SQL 数据库中的一组行记录的抽象 Schema 模型。


<img src="/images/document-architecture.png" alt="Document 数据空间架构：客户端对象操作、db.save 持久化与具名文档存储" width="100%" />

下面的示例演示如何创建一个名为 **user.profile** 的 Document 对象，并通过 `db.save()` 方法将其保存到数据库中，示例代码如下：

```javascript
test("should save a single document", async () => {
    // 创建一条名为 user.profile 的 document 类型的记录
    const profile = Document.from("user.profile", {
        name: "Leon Ding",
        age: 26,
        email: "ding_ms@outlook.com"
    });

    // 通过 save 方法保存 document 记录
    const results = await db.save(profile);
});
```

> [!IMPORTANT]
> 需要注意在整个 UrnaDB SDK 中 `db.save()` 方法，统一用于将 **Document** 和 **Variant** 对象持久化存储到数据库中，不适用于其他的数据类型。


下面的示例演示如何使用 `db.save()` 方法一次性保存多个 Document 对象，其 `db.save()` 方法是支持可变参数调用，因此可以在同一次调用中传入多个待保存的对象，并通过返回结果检查各对象的保存状态，代码示例如下：

```javascript
test("should save multiple documents", async () => {

    const user_config = Document.from("user.config", {
        theme: "dark",
        language: "zh-CN"
    });

    const user_settings = Document.from("user.settings", {
        notifications: true,
        autoSave: false
    });

    // 一次性保存多个 Document 对象
    const results = await db.save(user_config, user_settings);

    results.forEach(result => {
        assert.equal(result.status, "success");
    });
});
```

> [!IMPORTANT]
> 除了用于持久化存储的 **db.save()** 方法外，Document 对象还提供了一系列内置方法，例如 `has()`、`merge()` 和 `search()` ，帮助开发者便捷地操作和处理 Document 数据，开发者可以根据具体的业务需求，灵活组合这些 API 实现更复杂的业务逻辑。


下面的示例演示如何使用 Document 对象的 `merge()` 方法合并数据，该方法将传入对象中的字段合并到当前 Document 对象中：如果字段已存在，则更新其值，如果字段不存在，则添加该字段。最后通过 `build()` 方法获取合并后的数据，并验证各字段的值，代码示例如下：

```javascript
test("should merge data", () => {
    // 创建包含初始字段的 Document 对象
    const document = Document.from("user", {
        name: "Leon Ding",
        age: 25
    });

    // 合并新数据：覆盖已有的 age 字段，并添加 email 字段
    document.merge({
        age: 26,
        email: "ding_ms@outlook.com"
    });

    // 获取合并后的数据并验证字段值
    const built = document.build();
    assert.equal(built.name, "Leon Ding");
    assert.equal(built.age, 26);
    assert.equal(built.email, "ding_ms@outlook.com");
});
```

下面的示例演示如何使用 Document 对象的 `search()` 方法查询字段值，该方法支持通过字段名称访问对应的值，也支持使用点分隔路径查询嵌套对象中的字段，当指定字段不存在时方法会返回 **undefined** 值，代码示例如下：

```javascript
test("should search field value", () => {
    const document = Document.from("userinfo", {
        name: "Leon Ding",
        age: 26,
        address: {
            city: "Shanghai",
            zipcode: 200001
        }
    });

    // 搜索源 Document 对象某个字段的值
    assert.equal(document.search("name"), "Leon Ding");
    assert.equal(document.search("age"), 26);
    assert.equal(document.search("address.city"), "Shanghai");
    assert.equal(document.search("address.zipcode"), 200001);
    assert.equal(document.search("nonexistent"), undefined);
});
```

下面的示例演示如何使用 Document 对象的 `has()` 方法检查指定字段是否存在。该方法支持通过字段名称检查普通字段，也支持使用点分隔路径检查嵌套对象中的字段，当指定字段存在时返回 **true** 值，否则返回 **false** 值，代码示例如下：

```javascript
test("should check if field exists", () => {
    const document = Document.from("userinfo", {
        name: "Leon Ding",
        age: 26,
        address: {
            city: "Shanghai",
            zipcode: 200001
        }
    });

    // 查看某个字段查询是否存在
    assert.equal(document.has("name"), true);
    assert.equal(document.has("age"), true);
    assert.equal(document.has("address.city"), true);
    assert.equal(document.has("address.zipcode"), true);
    assert.equal(document.has("address.country"), false);
    assert.equal(document.has("phone"), false);
});
```

## 📦 Variant 命名空间

> [!TIP]
> Variant 命名空间用于存储具有动态类型特征的数据，支持 **Integer** 、 **Float** 、**String** 等数据类型，每个 Variant 命名空间的数据类型由首次创建并写入的数据决定，后续写入的数据必须遵循该命名空间已确定的类型。此外 SDK 提供的 Variant 对象还封装了一系列内置方法，例如 `incr()` 方法，可用于执行数值递增操作，简化数据操作流程。

<img src="/images/variant-architecture.png" alt="Variant 数据空间架构：首次写入确定类型、获取已有对象与 Integer 增减操作" width="100%" />

创建一个名为 **page.views** 的 Variant 命名空间，其 **page.views** 里存储的是 Integer 类型，下面是 API 操作示例：

```javascript
test("should save a single variant", async () => {
    // 创建名为 page.views、初始值为 0 的 Variant 对象
    const view = Variant.of("page.views", 0);
    const result = await db.save(view);
});
```

因为 **page.views** 命名空间中存储的是 Integer 类型，所以该 Variant 命名空间是支持使用 `incr()` 方法进行操作的，下面是 API 操作示例：

```javascript
test("should incr a variant", async () => {
    // 通过 db 操作客户端上的 variants 方法
    // 获取到 page.views 的 Variant 存储对象
    const view = await db.variants("page.views");
    // 检查是否为 Variant 类型
    assert.ok(view instanceof Variant);
    // 比较 Variant 中的 name 属性的名字
    assert.equal(view.name, "page.views");
    // 使用 incr 方法执行自增操作，0 + 5 = 5
    assert.equal(await view.incr(5), 5);
});
```

> [!IMPORTANT]
> 在操作 Variant 命名空间时需要区分两种情况，首次创建并初始化 Variant 对象时，该对象尚未持久化到数据库，因此不支持调用 `incr()` 方法；只有当对应的 Variant 命名空间已存在于数据库中，且其存储的数据类型为 Integer 时，才支持调用 `incr()` 方法进行数值递增或递减操作。


## 🔒 Claim 命名空间

> [!TIP]
> Claim 命名空间是 UrnaDB 数据库中一种特殊的数据模型，用于存储客户端申请的分布式锁，UrnaDB 数据库服务器端负责维护锁的状态，并协调分布式锁的申请与释放，从而为分布式环境下的并发访问控制提供支持。

<img src="/images/claim-architecture-v2.png" alt="urnadb-sdk-claim" width="100%" />

下面通过一个具体示例，演示如何使用 Claim 命名空间的分布式锁保护共享资源，避免多个客户端同时访问或修改同一资源，代码示例如下：

```javascript
// 创建一个名为 user.profile 分布式锁，租期为 30 秒
const claim = Claim.acquire("user.profile", 30);

// 使用 using 方法设计采用函数式闭包方式的设计
await claim.using(async (claim) => {
    // 在持有分布式锁期间执行的业务逻辑
    await edit();
    // 手动延长分布式锁的有效期
    await claim.extend();
    // 继续执行业务逻辑
    await save();
});
```

上述 API 采用基于 Lambda 函数的函数式风格进行设计，而其 `using` 方法的内部实现仍然采用传统的命令式编程方式；为了对比两种 API 设计风格，下面将使用常规的命令式 API 实现相同的功能，具体代码示例如下：


```javascript
// 创建分布式锁客户端，指定锁名称和租约时长（秒）
const claim = new Claim("user.profile", 30);

try {
    // 尝试获取分布式锁，获取失败时将抛出异常
    await claim.acquire();
    // 执行业务逻辑
    await updated();
    // 根据业务执行时间，按需续期以延长锁的有效期
    await claim.extend();
} finally {
    // 无论业务执行成功还是失败，都尝试释放分布式锁
    await claim.release();
}
```

> [!IMPORTANT]
> 使用 Claim 命名空间时，需要注意分布式锁的生命周期，在成功获取分布式锁后，应确保任务执行时间不超过锁的有效期；如果任务执行时间较长，可以在执行过程中调用 `extend()` 方法续租，以延长锁的有效期。默认情况下，服务端会在锁到期时自动释放锁，客户端也可以在任务执行完毕后调用 `release()` 方法主动释放锁。


