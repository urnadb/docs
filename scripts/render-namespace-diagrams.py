#!/usr/bin/env python3
"""Render the documentation diagrams. Requires Python 3 and rsvg-convert."""

from html import escape
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "static/images"
BLUE, GREEN, ORANGE = "#1d4ed8", "#14805e", "#e46b34"
NAVY, TEXT, MUTED = "#142c4e", "#263b55", "#536174"


class Diagram:
    def __init__(self, name, title, subtitle, description):
        self.name = name
        self.parts = [
            '<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>',
            '<defs>' + ''.join(
                f'<marker id="{key}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="{color}"/></marker>'
                for key, color in [('blue', BLUE), ('green', GREEN), ('orange', ORANGE)]
            ) + '</defs>',
            '<g font-family="PingFang SC, Noto Sans CJK SC, sans-serif">',
        ]
        self.rect(0, 0, 1600, 900, "#fafbfc", radius=0)
        self.rect(0, 0, 18, 900, BLUE, radius=0)
        self.text(78, 80, title, 37, "#142033", bold=True)
        self.text(80, 119, subtitle, 18, MUTED)
        self.line(78, 147, 1522, 147)

    def rect(self, x, y, w, h, fill="white", stroke=None, radius=5):
        border = f' stroke="{stroke}" stroke-width="2"' if stroke else ''
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}"{border}/>')

    def text(self, x, y, text, size=18, color=TEXT, bold=False, mono=False):
        style = ' font-family="Menlo, monospace"' if mono else ''
        weight = ' font-weight="700"' if bold else ''
        self.parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}"{style}{weight}>{escape(text)}</text>')

    def line(self, x1, y1, x2, y2, color="#dce5ed"):
        self.parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="2"/>')

    def arrow(self, x1, y1, x2, y2, label, key="blue"):
        color = dict(blue=BLUE, green=GREEN, orange=ORANGE)[key]
        self.parts.append(f'<path d="M{x1} {y1}H{x2}" fill="none" stroke="{color}" stroke-width="3" marker-end="url(#{key})"/>')
        self.text(min(x1, x2) + 15, y1 - 15, label, 16, color, bold=True)

    def section(self, x, title):
        self.text(x, 202, title, 17, "#607086", bold=True)

    def card(self, x, y, w, h, title, color=BLUE, header=False):
        self.rect(x, y, w, h, stroke="#bbc9d9")
        if header:
            self.rect(x, y, w, 70, NAVY, radius=0)
            self.text(x + 30, y + 45, title, 26, "white", bold=True)
        else:
            self.rect(x, y, 8, h, color, radius=0)
            self.text(x + 30, y + 43, title, 24, "#142033", bold=True)

    def footer(self, title, detail):
        self.rect(80, 757, 1442, 90, "#edf2f7")
        self.rect(80, 757, 8, 90, "#7790ac", radius=0)
        self.text(111, 793, title, 18, bold=True)
        self.text(111, 824, detail, 18, "#42546c")

    def save(self):
        path = OUT / f"{self.name}-architecture.svg"
        path.write_text('\n'.join(self.parts + ['</g></svg>']) + '\n')
        subprocess.run(['rsvg-convert', str(path), '-o', str(path.with_suffix('.png'))], check=True)
        print(path.relative_to(ROOT))


def table():
    d = Diagram('table', 'Table 结构化数据空间架构', 'UrnaDB JavaScript SDK · db.tables() · 条件操作与跨表事务',
                '客户端通过 Table API 操作结构化记录；跨表事务统一提交，默认 MVCC，可选择 2PL 串行化。')
    for x, label in [(80, '01 / 应用客户端'), (650, '02 / 数据库服务端'), (1220, '03 / Table 数据空间')]:
        d.section(x, label)
    d.card(80, 250, 420, 225, 'Table SDK')
    for y, t in [(333, 'db.createTable("users")'), (370, 'db.tables("users")'), (411, 'put() / patch()'), (446, 'query() / delete()')]:
        d.text(110, y, t, 19, "#376094", mono=True)
    d.card(80, 515, 420, 190, '跨表事务')
    d.text(110, 598, 'db.tables().transaction(...)', 18, "#376094", mono=True)
    d.text(110, 639, '组合多个 Table 的写入操作', 19)
    d.text(110, 674, '涉及的 Table 需提前创建', 17, MUTED)
    d.card(650, 250, 420, 455, 'Table 命名空间', header=True)
    d.text(680, 363, '按名称定位 Table，按条件访问记录', 19)
    d.rect(680, 389, 360, 107, '#edf4ff')
    d.text(700, 424, 'where.eq("name", "Leon Ding")', 16, '#183f7e', mono=True)
    d.text(700, 461, '插入 / 查询 / 更新 / 删除', 19, '#183f7e')
    d.line(680, 525, 1040, 525)
    d.text(680, 563, '批量事务：统一提交或回滚', 20, bold=True)
    d.text(680, 606, '默认：MVCC · 提交时检测冲突', 18)
    d.text(680, 644, 'serializable(true)：2PL', 18, '#376094', mono=True)
    d.text(680, 676, '按请求启用串行化事务', 17, MUTED)
    d.card(1220, 250, 302, 260, 'users', GREEN)
    d.text(1250, 333, '结构化行记录', 19)
    d.line(1250, 354, 1492, 354)
    for y, t in [(389, 'name: "Leon Ding"'), (423, 'age: 26'), (457, 'address: { ... }'), (491, 'hobbies: [ ... ]')]:
        d.text(1250, y, t, 17, '#376b58', mono=True)
    d.card(1220, 552, 302, 153, '其他 Table', GREEN)
    d.text(1250, 635, '独立命名的数据空间', 19)
    d.text(1250, 674, '可参与同一批量事务', 18, MUTED)
    d.arrow(500, 349, 650, 349, '条件操作')
    d.arrow(650, 442, 500, 442, '结果 / 状态', 'green')
    d.arrow(500, 605, 650, 605, '事务请求')
    d.arrow(1070, 349, 1220, 349, '访问记录')
    d.arrow(1070, 625, 1220, 625, '跨表写入')
    d.footer('记录与事务', '先创建 Table → 使用条件 API 操作记录；多个 Table 的写操作可组合为同一事务，作为整体提交。')
    d.save()


def document():
    d = Diagram('document', 'Document 对象文档数据空间架构', 'UrnaDB JavaScript SDK · Document.from() · 对象映射与文档持久化',
                'Document 在客户端构建与处理对象，经 db.save 保存为具名文档；可一次保存多个文档并检查各自状态。')
    for x, label in [(80, '01 / 应用客户端'), (650, '02 / 数据库服务端'), (1220, '03 / Document 数据空间')]:
        d.section(x, label)
    d.card(80, 250, 420, 455, 'Document 对象')
    d.text(110, 336, 'Document.from("user.profile",', 18, '#376094', mono=True)
    d.text(110, 369, '  { name: "Leon Ding", age: 26 })', 17, '#376094', mono=True)
    d.line(110, 395, 470, 395)
    d.text(110, 436, '客户端对象操作', 19, bold=True)
    for y, t in [(477, 'merge()   合并 / 更新字段'), (515, 'search()  查询嵌套字段'), (553, 'has()     检查字段存在'), (591, 'build()   获取构建后的数据')]:
        d.text(110, y, t, 18)
    d.rect(110, 624, 360, 53, '#edf4ff')
    d.text(130, 657, '对象修改后，通过 db.save() 保存', 18, '#183f7e')
    d.card(650, 250, 420, 455, 'Document 命名空间', header=True)
    d.text(680, 363, '以名称标识一份对象文档', 20)
    d.rect(680, 390, 360, 114, '#edf4ff')
    d.text(700, 429, 'db.save(profile)', 21, '#183f7e', mono=True)
    d.text(700, 473, '将客户端对象持久化到数据库', 18, '#183f7e')
    d.line(680, 535, 1040, 535)
    d.text(680, 576, '支持一次保存多个对象', 20, bold=True)
    d.text(680, 617, 'db.save(config, settings)', 18, '#376094', mono=True)
    d.text(680, 660, '通过返回结果检查各对象保存状态', 18, MUTED)
    d.card(1220, 250, 302, 260, 'user.profile', GREEN)
    for y, t in [(337, 'name: "Leon Ding"'), (375, 'age: 26'), (413, 'address: {'), (451, '  city: "Shanghai"'), (484, '}')]:
        d.text(1250, y, t, 17, '#376b58', mono=True)
    d.card(1220, 552, 302, 153, '其他具名文档', GREEN)
    d.text(1250, 635, 'user.config', 19, '#376b58', mono=True)
    d.text(1250, 674, 'user.settings', 19, '#376b58', mono=True)
    d.arrow(500, 369, 650, 369, 'db.save()')
    d.arrow(650, 584, 500, 584, '保存状态', 'green')
    d.arrow(1070, 369, 1220, 369, '保存文档')
    d.arrow(1070, 625, 1220, 625, '批量保存')
    d.footer('对象操作与保存', 'Document.from() → merge() / search() / has() → db.save()；支持嵌套对象，字段可通过点分路径访问。')
    d.save()


def variant():
    d = Diagram('variant', 'Variant 类型值数据空间架构', 'UrnaDB JavaScript SDK · db.variants() · 首次写入定型与整数增减',
                'Variant 首次持久化确定类型，后续写入遵循原类型；已存在且为 Integer 的空间支持 incr 增减。')
    for x, label in [(80, '01 / 应用客户端'), (650, '02 / 数据库服务端'), (1220, '03 / Variant 数据空间')]:
        d.section(x, label)
    d.card(80, 250, 420, 190, '首次创建')
    d.text(110, 334, 'Variant.of("page.views", 0)', 19, '#376094', mono=True)
    d.text(110, 375, 'await db.save(view)', 19, '#376094', mono=True)
    d.text(110, 410, '先将初始对象保存到数据库', 18, MUTED)
    d.card(80, 480, 420, 225, '获取与增减')
    d.text(110, 563, 'await db.variants("page.views")', 18, '#376094', mono=True)
    d.text(110, 606, 'await view.incr(5)', 20, '#376094', mono=True)
    d.text(110, 648, '返回新值：5', 20, GREEN, bold=True)
    d.text(110, 682, 'Integer 支持数值递增与递减', 18, MUTED)
    d.card(650, 250, 420, 455, 'Variant 命名空间', header=True)
    d.text(680, 363, '首次创建并写入时确定类型', 21, bold=True)
    d.rect(680, 389, 360, 106, '#edf4ff')
    d.text(700, 430, 'Integer / Float / String', 20, '#183f7e', mono=True)
    d.text(700, 469, '后续写入必须遵循已确定的类型', 18, '#183f7e')
    d.line(680, 525, 1040, 525)
    d.text(680, 567, 'incr() 使用条件', 21, bold=True)
    d.text(680, 607, '① 对应空间已存在于数据库', 19)
    d.text(680, 645, '② 存储类型为 Integer', 19)
    d.text(680, 680, '未持久化的初始对象不支持 incr()', 17, '#b34b1f')
    d.card(1220, 250, 302, 240, 'page.views', GREEN)
    d.text(1250, 336, '类型：Integer', 21, '#376b58')
    d.line(1250, 358, 1492, 358)
    d.text(1250, 414, '0 → 5', 35, GREEN, bold=True, mono=True)
    d.text(1250, 462, 'incr(5) 后的新值', 18, MUTED)
    d.card(1220, 530, 302, 175, '其他类型值', GREEN)
    d.text(1250, 612, 'Float · 浮点数', 20)
    d.text(1250, 653, 'String · 字符串', 20)
    d.text(1250, 684, '分别使用独立的空间名称', 17, MUTED)
    d.arrow(500, 353, 650, 353, '首次保存')
    d.arrow(500, 561, 650, 561, '获取 / 增减')
    d.arrow(650, 659, 500, 659, '返回新值', 'green')
    d.arrow(1070, 353, 1220, 353, '创建 / 更新')
    d.footer('类型与生命周期', 'Variant.of() → db.save() → db.variants()；首次写入确定类型，仅已持久化的 Integer 空间支持 incr()。')
    d.save()


def overview():
    d = Diagram('namespaces', 'UrnaDB 命名空间与数据模型总览', '四类数据空间 · 统一通过 HTTP RESTful API 访问 · 按业务数据形态选择模型',
                '应用通过 SDK 或 HTTP 客户端访问 Table、Document、Variant、Claim，分别处理结构化记录、对象文档、类型值和分布式锁。')
    d.section(80, '01 / 应用接入')
    d.card(80, 236, 320, 126, '业务应用 / SDK')
    d.text(110, 321, 'JavaScript · Java · HTTP 客户端', 16, MUTED)
    d.rect(570, 236, 952, 126, NAVY)
    d.text(600, 281, 'UrnaDB HTTP RESTful API', 27, 'white', bold=True)
    d.text(600, 325, '服务端按数据模型与空间名称处理请求', 19, '#d9e6f5')
    d.arrow(400, 300, 570, 300, '请求 / 响应')
    d.text(80, 415, '02 / 按数据形态选择命名空间', 17, '#607086', bold=True)
    d.parts.append('<path d="M1046 362V439H238M1046 439H1363" fill="none" stroke="#8a9db6" stroke-width="2"/>')
    cards = [
        (80, 'Table', '结构化行记录', ['users', 'name · age · address'], ['db.tables(name)', '条件增删改查 / 跨表事务'], BLUE),
        (455, 'Document', '具名对象文档', ['user.profile', '{ name, address: { ... } }'], ['Document.from()', 'db.save() 保存对象'], BLUE),
        (830, 'Variant', '具名类型值', ['page.views', 'Integer: 0 → 5'], ['Variant.of() / db.save()', 'db.variants() / incr()'], GREEN),
        (1205, 'Claim', '分布式锁状态', ['user.profile', '持有者 / 有效期'], ['acquire() / extend()', 'release() / 到期释放'], ORANGE),
    ]
    for x, title, sub, data, api, color in cards:
        cx = x + 158
        d.parts.append(f'<path d="M{cx} 439V465" stroke="#8a9db6" stroke-width="2" fill="none" marker-end="url(#blue)"/>')
        d.card(x, 465, 317, 240, title, color)
        d.text(x + 30, 543, sub, 20, bold=True)
        d.text(x + 30, 582, data[0], 18, '#376094', mono=True)
        d.text(x + 30, 614, data[1], 16, MUTED)
        d.line(x + 30, 632, x + 287, 632)
        for y, t in zip([661, 689], api):
            d.text(x + 30, y, t, 16)
    d.footer('使用入口', 'Table 使用专属 API；Document 与 Variant 通过 db.save() 保存；Claim 负责锁协调，持锁客户端执行资源访问。')
    d.save()


if __name__ == '__main__':
    overview()
    table()
    document()
    variant()
