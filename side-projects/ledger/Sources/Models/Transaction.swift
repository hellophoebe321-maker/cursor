import Foundation

enum TransactionType: String, Codable, CaseIterable, Identifiable {
    case expense
    case income

    var id: String { rawValue }

    var label: String {
        switch self {
        case .expense: return "支出"
        case .income: return "收入"
        }
    }
}

struct CategoryDefinition: Hashable, Identifiable {
    let category: String
    let subcategory: String
    let isIncome: Bool

    var id: String { "\(category)|\(subcategory)" }

    static let all: [CategoryDefinition] = [
        // 生活
        .init(category: "生活", subcategory: "🍽️ 餐饮", isIncome: false),
        .init(category: "生活", subcategory: "🚇 交通", isIncome: false),
        .init(category: "生活", subcategory: "🤝 日用", isIncome: false),
        .init(category: "生活", subcategory: "🏠 房租", isIncome: false),
        .init(category: "生活", subcategory: "⚡️ 水电网话费", isIncome: false),
        .init(category: "生活", subcategory: "🚗 汽车", isIncome: false),
        .init(category: "生活", subcategory: "🔧 工具&订阅", isIncome: false),
        // 漂亮
        .init(category: "漂亮", subcategory: "👗衣服", isIncome: false),
        .init(category: "漂亮", subcategory: "🎀 饰品", isIncome: false),
        .init(category: "漂亮", subcategory: "🪄 护肤", isIncome: false),
        .init(category: "漂亮", subcategory: "💄 美妆", isIncome: false),
        .init(category: "漂亮", subcategory: "🪞 医美", isIncome: false),
        .init(category: "漂亮", subcategory: "💇 美发", isIncome: false),
        // 玩乐
        .init(category: "玩乐", subcategory: "🧵 缝纫", isIncome: false),
        .init(category: "玩乐", subcategory: "🌴 旅行", isIncome: false),
        .init(category: "玩乐", subcategory: "🎮 游戏", isIncome: false),
        // 亲友
        .init(category: "亲友", subcategory: "🐈‍⬛ Miki", isIncome: false),
        .init(category: "亲友", subcategory: "👯‍♀️ 朋友", isIncome: false),
        .init(category: "亲友", subcategory: "🧣家人", isIncome: false),
        .init(category: "亲友", subcategory: "💗 Babe", isIncome: false),
        // 健康
        .init(category: "健康", subcategory: "🏃 健身", isIncome: false),
        .init(category: "健康", subcategory: "🏥 医疗", isIncome: false),
        // 成长
        .init(category: "成长", subcategory: "📖 书籍", isIncome: false),
        .init(category: "成长", subcategory: "🧑‍🎓 学习", isIncome: false),
        // 慈善
        .init(category: "慈善", subcategory: "❤️ 捐款", isIncome: false),
        // 收入
        .init(category: "收入", subcategory: "💼 工资", isIncome: true),
        .init(category: "收入", subcategory: "💰 其他收入", isIncome: true),
    ]

    static var promptDescription: String {
        all.map { "\($0.category) / \($0.subcategory) (\($0.isIncome ? "income" : "expense"))" }
            .joined(separator: "\n")
    }
}

struct Transaction: Identifiable, Codable, Hashable {
    var id: String
    var date: String          // yyyy-MM-dd
    var time: String          // HH:mm
    var type: TransactionType
    var currency: String      // CNY, HKD, USD, JPY...
    var amount: Double
    var fxToCNY: Double
    var amountCNY: Double
    var category: String
    var subcategory: String
    var description: String
    var source: String        // voice, text, screenshot, manual, CSV...
    var note: String
    var linkId: String
    var tags: String

    init(
        id: String = UUID().uuidString,
        date: String = DateFormatters.todayString(),
        time: String = DateFormatters.nowTimeString(),
        type: TransactionType = .expense,
        currency: String = "CNY",
        amount: Double = 0,
        fxToCNY: Double? = nil,
        amountCNY: Double? = nil,
        category: String = "生活",
        subcategory: String = "🍽️ 餐饮",
        description: String = "",
        source: String = "manual",
        note: String = "",
        linkId: String = "",
        tags: String = ""
    ) {
        self.id = id
        self.date = date
        self.time = time
        self.type = type
        self.currency = currency.uppercased()
        self.amount = amount
        let rate = fxToCNY ?? FXRates.defaultRate(for: currency)
        self.fxToCNY = rate
        self.amountCNY = amountCNY ?? (amount * rate).rounded2()
        self.category = category
        self.subcategory = subcategory
        self.description = description
        self.source = source
        self.note = note
        self.linkId = linkId
        self.tags = tags
    }

    var yearMonth: String {
        String(date.prefix(7))
    }

    var sortKey: String {
        "\(date) \(time) \(id)"
    }
}

enum FXRates {
    static let defaults: [String: Double] = [
        "CNY": 1.0,
        "HKD": 0.92,
        "USD": 7.25,
        "JPY": 0.048,
        "EUR": 7.85,
        "GBP": 9.15,
        "SGD": 5.40,
    ]

    static func defaultRate(for currency: String) -> Double {
        let code = currency.uppercased()
        if let saved = UserDefaults.standard.dictionary(forKey: "ledger.fxRates") as? [String: Double],
           let val = saved[code] {
            return val
        }
        return defaults[code] ?? 1.0
    }

    static func saveRate(_ rate: Double, for currency: String) {
        var map = (UserDefaults.standard.dictionary(forKey: "ledger.fxRates") as? [String: Double]) ?? defaults
        map[currency.uppercased()] = rate
        UserDefaults.standard.set(map, forKey: "ledger.fxRates")
    }
}

enum DateFormatters {
    static let dateOnly: DateFormatter = {
        let f = DateFormatter()
        f.dateFormat = "yyyy-MM-dd"
        f.locale = Locale(identifier: "en_US_POSIX")
        return f
    }()

    static let timeOnly: DateFormatter = {
        let f = DateFormatter()
        f.dateFormat = "HH:mm"
        f.locale = Locale(identifier: "en_US_POSIX")
        return f
    }()

    static func todayString(_ date: Date = Date()) -> String {
        dateOnly.string(from: date)
    }

    static func nowTimeString(_ date: Date = Date()) -> String {
        timeOnly.string(from: date)
    }

    static func currentYearMonth(_ date: Date = Date()) -> String {
        String(todayString(date).prefix(7))
    }
}

extension Double {
    func rounded2() -> Double {
        (self * 100).rounded() / 100
    }

    var moneyString: String {
        String(format: "%.2f", self)
    }
}
