# Weekly Report

根据用户提供的本周工作内容，生成结构化周报。

## 触发场景

- 用户说"帮我生成周报"、"写这周的周报" → 生成个人周报
- 用户说"整理本周上线的功能"、"更新功能更新周报" → 生成功能更新周报
- 每周五：生成个人周报
- 每周四：生成功能更新周报

---

## 周报类型一：个人周报（每周五）

若用户未提供内容，先询问本周做了什么。

**输出格式（英文）：**

```
The 3 most important things I did this week:

1.[英文，一句话，动宾结构，突出成果]

2.[英文，一句话，动宾结构，突出成果]

3.[英文，一句话，动宾结构，突出成果]

```

规则：
- 每条不超过 20 字
- 优先选有交付物或明确影响的事项
- 超过三件选最重要的三件；不足三件如实填写

---

## 周报类型二：功能更新周报（每周四）

若用户未提供内容，先询问本周有哪些功能上线。

**输出格式（英文中文对照）：**

```
MM.DD
[Web / MP]
[模块名称]
[功能类型：Improvement/Feature]
- 功能说明：[一句话，面向非技术读者，描述用户可感知的变化]
- 备注：[可选]
```

规则：
- 本周无功能上线 → 输出"本周无功能上线。"，不生成报告
- 上线时间未知 → 标注"待确认"

英文的例子
Mar 8

Web
Meme Rush
[Improvement] Memrush X Preview bilingual support
X Preview texts in Memrush lists auto-translate to the user’s chosen language, with an option to toggle between original and translated versions.


Mar 6
	App
DeFi
[Improvement]Redemption in progress optimization – staking, redemption page and investment detail page
Display redemption waiting period prompts more clearly on the staking page, redemption page, and investment detail page to prevent users from being unaware of how to redeem their assets.


---

## 原则

- 直接输出内容，不加多余解释
- 信息不足时先询问，不猜测
