import Foundation

struct ParsedTransactionDraft: Identifiable, Codable {
    var id: String = UUID().uuidString
    var date: String?
    var time: String?
    var type: String?
    var currency: String?
    var amount: Double
    var category: String
    var subcategory: String
    var description: String
    var note: String?
    var tags: String?
    var isFixed: Bool?

    enum CodingKeys: String, CodingKey {
        case date, time, type, currency, amount, category, subcategory, description, note, tags
        case isFixed = "is_fixed"
    }

    func toTransaction(source: String) -> Transaction {
        let txType = TransactionType(rawValue: (type ?? "expense").lowercased()) ?? .expense
        let curr = (currency ?? "CNY").uppercased()
        let txDate = (date?.isEmpty == false) ? date! : DateFormatters.todayString()
        let fx = FXRates.cachedRate(for: curr, date: txDate)
        return Transaction(
            date: txDate,
            time: (time?.isEmpty == false) ? time! : DateFormatters.nowTimeString(),
            type: txType,
            currency: curr,
            amount: amount,
            fxToCNY: fx,
            amountCNY: (amount * fx).rounded2(),
            category: category,
            subcategory: subcategory,
            description: description,
            source: source,
            note: note ?? "",
            tags: tags ?? "",
            isFixedOverride: isFixed
        )
    }
}

enum DeepSeekError: LocalizedError {
    case missingKey
    case invalidURL
    case httpError(Int, String)
    case parseError(String)

    var errorDescription: String? {
        switch self {
        case .missingKey:
            return "请先在「设置」中填入 DeepSeek API Key"
        case .invalidURL:
            return "API Base URL 无效"
        case .httpError(let code, let body):
            return "API 请求失败 (HTTP \(code))：\(body.prefix(160))"
        case .parseError(let msg):
            return "解析 AI 返回失败：\(msg)"
        }
    }
}

enum DeepSeekService {
    // MARK: - 1. Parse Transactions (Voice / Text / OCR) + Live Date FX

    static func parseTransactions(
        input: String,
        source: String,
        apiKey: String,
        baseURL: String,
        model: String
    ) async throws -> [Transaction] {
        guard !apiKey.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            throw DeepSeekError.missingKey
        }

        let today = DateFormatters.todayString()
        let nowTime = DateFormatters.nowTimeString()

        let systemPrompt = """
        你是一个精准的个人记账解析助手。请把用户输入的文本（可能是口语语音转写、自然语言或账单/小票 OCR 文本）解析为 JSON 数组，每个元素代表一笔交易。
        今天日期：\(today)，当前时间：\(nowTime)。

        必须严格从以下「一级分类 / 二级分类」中选择最匹配的一项：
        \(CategoryDefinition.promptDescription)

        输出格式要求：
        仅输出一个 JSON 对象：{"transactions": [ ... ]}，不要输出任何额外解释或 markdown 代码块。
        每笔交易字段：
        - date: "YYYY-MM-DD"（未提及则填今天 \(today)；"昨天"/"前天"请换算成具体日期）
        - time: "HH:mm"（未提及则填 \(nowTime)）
        - type: "expense" 或 "income"
        - currency: "CNY" / "HKD" / "USD" / "JPY" 等（默认 "CNY"；港币/HK$/港纸填 "HKD"）
        - amount: 数字（正数）
        - category: 一级分类（必须完全匹配上面列表）
        - subcategory: 二级分类（必须完全匹配上面列表，保留 emoji）
        - description: 简短描述（如"老乡鸡"、"打车"、"12月车贷"、"猫砂"）
        - is_fixed: 布尔值（true 表示房租、车贷、月供、水电网话费、长期固定订阅等周期性固定支出；日常消费如餐饮、打车、买衣服、停车加油填 false）
        - note: 补充备注（可空字符串）
        - tags: 标签（可空字符串）
        """

        let payload: [String: Any] = [
            "model": model,
            "temperature": 0.1,
            "response_format": ["type": "json_object"],
            "messages": [
                ["role": "system", "content": systemPrompt],
                ["role": "user", "content": input],
            ],
        ]

        let data = try await sendChatCompletion(payload: payload, apiKey: apiKey, baseURL: baseURL)
        let content = try extractAssistantContent(from: data)

        struct Wrapper: Codable {
            let transactions: [ParsedTransactionDraft]
        }

        let cleaned = stripMarkdownCodeFence(content)
        guard let jsonData = cleaned.data(using: .utf8) else {
            throw DeepSeekError.parseError("返回内容不是有效 UTF-8")
        }

        let drafts: [Transaction]
        do {
            let wrapper = try JSONDecoder().decode(Wrapper.self, from: jsonData)
            drafts = wrapper.transactions.map { $0.toTransaction(source: source) }
        } catch {
            throw DeepSeekError.parseError("\(error.localizedDescription)\n原文：\(cleaned.prefix(200))")
        }

        // Automatically query the real FX rate on each transaction's exact date for HKD/USD/JPY/etc.
        var enriched: [Transaction] = []
        enriched.reserveCapacity(drafts.count)
        for var tx in drafts {
            if tx.currency != "CNY" {
                let liveRate = await FXRates.fetchRate(for: tx.currency, date: tx.date)
                tx.fxToCNY = liveRate
                tx.amountCNY = (tx.amount * liveRate).rounded2()
            }
            enriched.append(tx)
        }
        return enriched
    }

    // MARK: - 2. Ask AI with Local Function Calling (Supports Fixed vs Daily filtering)

    static func askAI(
        question: String,
        history: [(role: String, content: String)],
        transactions: [Transaction],
        apiKey: String,
        baseURL: String,
        model: String
    ) async throws -> (answer: String, toolCallsCount: Int) {
        guard !apiKey.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
            throw DeepSeekError.missingKey
        }

        let today = DateFormatters.todayString()
        let systemPrompt = """
        你是用户的个人财务分析助手。今天是 \(today)。
        你可以通过调用本地工具查询用户的真实账单数据（所有金额均已折算为人民币 CNY，且支持区分「日常支出」与「固定支出（房租、车贷、水电网、订阅）」）。
        回答要求：结论先行、数据准确、简洁干练；涉及金额注明单位（默认 ¥）。不要编造未查到的数据。
        """

        var messages: [[String: Any]] = [["role": "system", "content": systemPrompt]]
        for item in history.suffix(6) {
            messages.append(["role": item.role, "content": item.content])
        }
        messages.append(["role": "user", "content": question])

        let tools: [[String: Any]] = [
            [
                "type": "function",
                "function": [
                    "name": "query_summary",
                    "description": "按时间范围、是否剔除固定支出、大类/小类统计总金额、笔数及分类与月度汇总（CNY）",
                    "parameters": [
                        "type": "object",
                        "properties": [
                            "start_date": ["type": "string", "description": "开始日期 YYYY-MM-DD，可选"],
                            "end_date": ["type": "string", "description": "结束日期 YYYY-MM-DD，可选"],
                            "type": ["type": "string", "enum": ["expense", "income", "all"], "description": "默认 expense"],
                            "fixed_filter": ["type": "string", "enum": ["all", "daily_only", "fixed_only"], "description": "all=全部，daily_only=不含固定支出，fixed_only=仅看固定支出。默认 all"],
                            "category": ["type": "string", "description": "按大类或小类名称过滤，可选"],
                            "keyword": ["type": "string", "description": "按描述/备注/标签关键词过滤，可选"],
                        ],
                    ],
                ],
            ],
            [
                "type": "function",
                "function": [
                    "name": "list_transactions",
                    "description": "按条件列出具体账单明细（最多返回 40 条）",
                    "parameters": [
                        "type": "object",
                        "properties": [
                            "start_date": ["type": "string", "description": "开始日期 YYYY-MM-DD，可选"],
                            "end_date": ["type": "string", "description": "结束日期 YYYY-MM-DD，可选"],
                            "fixed_filter": ["type": "string", "enum": ["all", "daily_only", "fixed_only"], "description": "默认 all"],
                            "category": ["type": "string", "description": "大类或小类，可选"],
                            "keyword": ["type": "string", "description": "关键词，可选"],
                            "sort_by": ["type": "string", "enum": ["date_desc", "amount_desc"], "description": "默认 date_desc"],
                            "limit": ["type": "integer", "description": "默认 20，最大 40"],
                        ],
                    ],
                ],
            ],
        ]

        var totalToolCalls = 0
        for _ in 0..<5 {
            let payload: [String: Any] = [
                "model": model,
                "temperature": 0.2,
                "messages": messages,
                "tools": tools,
            ]
            let data = try await sendChatCompletion(payload: payload, apiKey: apiKey, baseURL: baseURL)
            guard let json = try JSONSerialization.jsonObject(with: data) as? [String: Any],
                  let choices = json["choices"] as? [[String: Any]],
                  let message = choices.first?["message"] as? [String: Any] else {
                throw DeepSeekError.parseError("响应缺少 message 字段")
            }

            if let toolCalls = message["tool_calls"] as? [[String: Any]], !toolCalls.isEmpty {
                messages.append(message)
                for call in toolCalls {
                    totalToolCalls += 1
                    let callId = call["id"] as? String ?? UUID().uuidString
                    let fn = call["function"] as? [String: Any]
                    let fnName = fn?["name"] as? String ?? ""
                    let argsString = fn?["arguments"] as? String ?? "{}"
                    let resultJSON = executeLocalTool(name: fnName, argumentsJSON: argsString, transactions: transactions)
                    messages.append([
                        "role": "tool",
                        "tool_call_id": callId,
                        "content": resultJSON,
                    ])
                }
            } else {
                let answer = (message["content"] as? String) ?? "（无回复）"
                return (answer, totalToolCalls)
            }
        }

        return ("查询步骤过多，请缩小时间范围再试一次。", totalToolCalls)
    }

    // MARK: - Local Tool Execution

    private static func executeLocalTool(name: String, argumentsJSON: String, transactions: [Transaction]) -> String {
        let args = (try? JSONSerialization.jsonObject(with: Data(argumentsJSON.utf8)) as? [String: Any]) ?? [:]
        let startDate = args["start_date"] as? String
        let endDate = args["end_date"] as? String
        let typeFilter = (args["type"] as? String) ?? "expense"
        let fixedFilter = (args["fixed_filter"] as? String) ?? "all"
        let category = args["category"] as? String
        let keyword = args["keyword"] as? String

        let filtered = transactions.filter { tx in
            if let s = startDate, !s.isEmpty, tx.date < s { return false }
            if let e = endDate, !e.isEmpty, tx.date > e { return false }
            if name == "query_summary" && typeFilter != "all" && tx.type.rawValue != typeFilter { return false }
            if fixedFilter == "daily_only" && tx.isFixed { return false }
            if fixedFilter == "fixed_only" && !tx.isFixed { return false }
            if let c = category, !c.isEmpty, !tx.category.contains(c) && !tx.subcategory.contains(c) { return false }
            if let k = keyword, !k.isEmpty {
                let hay = "\(tx.description) \(tx.subcategory) \(tx.category) \(tx.note) \(tx.tags)".lowercased()
                if !hay.contains(k.lowercased()) { return false }
            }
            return true
        }

        if name == "query_summary" {
            let totalCNY = filtered.reduce(0.0) { $0 + $1.amountCNY }.rounded2()
            let fixedCNY = filtered.filter(\.isFixed).reduce(0.0) { $0 + $1.amountCNY }.rounded2()
            var byMajor: [String: Double] = [:]
            var bySub: [String: (sum: Double, count: Int)] = [:]
            var byMonth: [String: Double] = [:]

            for tx in filtered {
                byMajor[tx.category] = ((byMajor[tx.category] ?? 0) + tx.amountCNY).rounded2()
                let key = "\(tx.category)/\(tx.subcategory)"
                let cur = bySub[key] ?? (0, 0)
                bySub[key] = ((cur.sum + tx.amountCNY).rounded2(), cur.count + 1)
                byMonth[tx.yearMonth] = ((byMonth[tx.yearMonth] ?? 0) + tx.amountCNY).rounded2()
            }
            let majorList = byMajor
                .sorted { $0.value > $1.value }
                .map { ["category": $0.key, "amount_cny": $0.value] }
            let topSubs = bySub
                .sorted { $0.value.sum > $1.value.sum }
                .prefix(15)
                .map { ["name": $0.key, "amount_cny": $0.value.sum, "count": $0.value.count] }
            let monthly = byMonth
                .sorted { $0.key > $1.key }
                .prefix(15)
                .map { ["month": $0.key, "amount_cny": $0.value] }

            let out: [String: Any] = [
                "count": filtered.count,
                "total_cny": totalCNY,
                "fixed_cny": fixedCNY,
                "daily_cny": (totalCNY - fixedCNY).rounded2(),
                "by_major_category": majorList,
                "by_subcategory": topSubs,
                "by_month": monthly,
            ]
            return toJSONString(out)
        } else {
            let sortBy = (args["sort_by"] as? String) ?? "date_desc"
            let limit = min(max((args["limit"] as? Int) ?? 20, 1), 40)
            let sorted = (sortBy == "amount_desc")
                ? filtered.sorted { $0.amountCNY > $1.amountCNY }
                : filtered.sorted { $0.sortKey > $1.sortKey }

            let items: [[String: Any]] = sorted.prefix(limit).map { tx in
                [
                    "date": tx.date,
                    "time": tx.time,
                    "type": tx.type.rawValue,
                    "is_fixed": tx.isFixed,
                    "currency": tx.currency,
                    "amount": tx.amount,
                    "fx_to_cny": tx.fxToCNY,
                    "amount_cny": tx.amountCNY,
                    "category": tx.category,
                    "subcategory": tx.subcategory,
                    "description": tx.description,
                    "note": tx.note,
                ]
            }
            return toJSONString(["total_matched": filtered.count, "items": items])
        }
    }

    // MARK: - HTTP Helpers

    private static func sendChatCompletion(payload: [String: Any], apiKey: String, baseURL: String) async throws -> Data {
        let trimmedBase = baseURL.trimmingCharacters(in: CharacterSet(charactersIn: "/ "))
        guard let url = URL(string: "\(trimmedBase)/v1/chat/completions") else {
            throw DeepSeekError.invalidURL
        }

        var request = URLRequest(url: url)
        request.httpMethod = "POST"
        request.timeoutInterval = 45
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.setValue("Bearer \(apiKey.trimmingCharacters(in: .whitespacesAndNewlines))", forHTTPHeaderField: "Authorization")
        request.httpBody = try JSONSerialization.data(withJSONObject: payload)

        let (data, response) = try await URLSession.shared.data(for: request)
        guard let http = response as? HTTPURLResponse else {
            throw DeepSeekError.parseError("无效的 HTTP 响应")
        }
        guard (200..<300).contains(http.statusCode) else {
            let body = String(data: data, encoding: .utf8) ?? ""
            throw DeepSeekError.httpError(http.statusCode, body)
        }
        return data
    }

    private static func extractAssistantContent(from data: Data) throws -> String {
        guard let json = try JSONSerialization.jsonObject(with: data) as? [String: Any],
              let choices = json["choices"] as? [[String: Any]],
              let message = choices.first?["message"] as? [String: Any],
              let content = message["content"] as? String else {
            throw DeepSeekError.parseError("缺少 choices[0].message.content")
        }
        return content
    }

    private static func stripMarkdownCodeFence(_ text: String) -> String {
        var s = text.trimmingCharacters(in: .whitespacesAndNewlines)
        if s.hasPrefix("```") {
            if let firstNewline = s.firstIndex(of: "\n") {
                s = String(s[s.index(after: firstNewline)...])
            }
            if s.hasSuffix("```") {
                s = String(s.dropLast(3))
            }
        }
        return s.trimmingCharacters(in: .whitespacesAndNewlines)
    }

    private static func toJSONString(_ obj: Any) -> String {
        guard let data = try? JSONSerialization.data(withJSONObject: obj),
              let str = String(data: data, encoding: .utf8) else {
            return "{}"
        }
        return str
    }
}
