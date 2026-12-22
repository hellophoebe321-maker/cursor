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
    let defaultFixed: Bool

    var id: String { "\(category)|\(subcategory)" }

    var emoji: String {
        let trimmed = subcategory.trimmingCharacters(in: .whitespaces)
        if let first = trimmed.first, first.unicodeScalars.first?.properties.isEmojiPresentation == true || (first.unicodeScalars.first?.value ?? 0) > 0x2000 {
            return String(trimmed.split(separator: " ").first ?? Substring(String(first)))
        }
        return "🧾"
    }

    var shortSubName: String {
        let parts = subcategory.split(separator: " ", maxSplits: 1)
        if parts.count == 2 {
            return String(parts[1])
        }
        // Handle cases without space like "👗衣服" or "🧣家人"
        var scalars = subcategory.unicodeScalars
        while let first = scalars.first,
              (first.properties.isEmoji || first.value == 0xFE0F || first.value == 0x200D),
              first.value > 0x2300 {
            scalars.removeFirst()
        }
        let cleaned = String(String.UnicodeScalarView(scalars)).trimmingCharacters(in: .whitespaces)
        return cleaned.isEmpty ? subcategory : cleaned
    }

    static let majorIcons: [String: String] = [
        "生活": "🍽️",
        "漂亮": "👗",
        "亲友": "🐈‍⬛",
        "玩乐": "🌴",
        "健康": "🏃",
        "成长": "📖",
        "慈善": "❤️",
        "收入": "💼",
    ]

    static let all: [CategoryDefinition] = [
        // 生活
        .init(category: "生活", subcategory: "🍽️ 餐饮", isIncome: false, defaultFixed: false),
        .init(category: "生活", subcategory: "🚇 交通", isIncome: false, defaultFixed: false),
        .init(category: "生活", subcategory: "🤝 日用", isIncome: false, defaultFixed: false),
        .init(category: "生活", subcategory: "🏠 房租", isIncome: false, defaultFixed: true),
        .init(category: "生活", subcategory: "⚡️ 水电网话费", isIncome: false, defaultFixed: true),
        .init(category: "生活", subcategory: "🚗 汽车", isIncome: false, defaultFixed: false),
        .init(category: "生活", subcategory: "🔧 工具&订阅", isIncome: false, defaultFixed: true),
        // 漂亮
        .init(category: "漂亮", subcategory: "👗衣服", isIncome: false, defaultFixed: false),
        .init(category: "漂亮", subcategory: "🎀 饰品", isIncome: false, defaultFixed: false),
        .init(category: "漂亮", subcategory: "🪄 护肤", isIncome: false, defaultFixed: false),
        .init(category: "漂亮", subcategory: "💄 美妆", isIncome: false, defaultFixed: false),
        .init(category: "漂亮", subcategory: "🪞 医美", isIncome: false, defaultFixed: false),
        .init(category: "漂亮", subcategory: "💇 美发", isIncome: false, defaultFixed: false),
        // 玩乐
        .init(category: "玩乐", subcategory: "🧵 缝纫", isIncome: false, defaultFixed: false),
        .init(category: "玩乐", subcategory: "🌴 旅行", isIncome: false, defaultFixed: false),
        .init(category: "玩乐", subcategory: "🎮 游戏", isIncome: false, defaultFixed: false),
        // 亲友
        .init(category: "亲友", subcategory: "🐈‍⬛ Miki", isIncome: false, defaultFixed: false),
        .init(category: "亲友", subcategory: "👯‍♀️ 朋友", isIncome: false, defaultFixed: false),
        .init(category: "亲友", subcategory: "🧣家人", isIncome: false, defaultFixed: false),
        .init(category: "亲友", subcategory: "💗 Babe", isIncome: false, defaultFixed: false),
        // 健康
        .init(category: "健康", subcategory: "🏃 健身", isIncome: false, defaultFixed: false),
        .init(category: "健康", subcategory: "🏥 医疗", isIncome: false, defaultFixed: false),
        // 成长
        .init(category: "成长", subcategory: "📖 书籍", isIncome: false, defaultFixed: false),
        .init(category: "成长", subcategory: "🧑‍🎓 学习", isIncome: false, defaultFixed: false),
        // 慈善
        .init(category: "慈善", subcategory: "❤️ 捐款", isIncome: false, defaultFixed: false),
        // 收入
        .init(category: "收入", subcategory: "💼 工资", isIncome: true, defaultFixed: false),
        .init(category: "收入", subcategory: "💰 其他收入", isIncome: true, defaultFixed: false),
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
    var source: String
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
        tags: String = "",
        isFixedOverride: Bool? = nil
    ) {
        self.id = id
        self.date = date
        self.time = time
        self.type = type
        let code = currency.uppercased()
        self.currency = code
        self.amount = amount
        let rate = fxToCNY ?? FXRates.cachedRate(for: code, date: date)
        self.fxToCNY = rate
        self.amountCNY = amountCNY ?? (amount * rate).rounded2()
        self.category = category
        self.subcategory = subcategory
        self.description = description
        self.source = source
        self.note = note
        self.linkId = linkId
        self.tags = tags
        if let override = isFixedOverride {
            self.setFixed(override)
        }
    }

    var yearMonth: String {
        String(date.prefix(7))
    }

    var yearString: String {
        String(date.prefix(4))
    }

    var dayOfMonth: Int {
        let parts = date.split(separator: "-")
        guard parts.count == 3, let d = Int(parts[2]) else { return 1 }
        return max(1, min(31, d))
    }

    var monthOfYear: Int {
        let parts = date.split(separator: "-")
        guard parts.count >= 2, let m = Int(parts[1]) else { return 1 }
        return max(1, min(12, m))
    }

    var sortKey: String {
        "\(date) \(time) \(id)"
    }

    var emoji: String {
        if let def = CategoryDefinition.all.first(where: { $0.subcategory == subcategory }) {
            return def.emoji
        }
        return CategoryDefinition.majorIcons[category] ?? "🧾"
    }

    var shortSubcategoryName: String {
        if let def = CategoryDefinition.all.first(where: { $0.subcategory == subcategory }) {
            return def.shortSubName
        }
        return subcategory
    }

    /// Distinguishes Fixed Expenses (房租, 车贷, 水电网, 订阅, or user-marked `#fixed`) from Daily Expenses.
    var isFixed: Bool {
        guard type == .expense else { return false }
        let tagTokens = tags.split(whereSeparator: { $0 == "," || $0 == ";" || $0 == " " }).map(String.init)
        if tagTokens.contains("#daily") || tagTokens.contains("日常") {
            return false
        }
        if tagTokens.contains("#fixed") || tagTokens.contains("固定") {
            return true
        }
        if subcategory.contains("房租") || subcategory.contains("水电网") || subcategory.contains("订阅") {
            return true
        }
        let combined = "\(description) \(note) \(tags)"
        let fixedKeywords = ["房租", "车贷", "月供", "房贷", "物业费", "宽带", "车险"]
        if fixedKeywords.contains(where: { combined.contains($0) }) {
            return true
        }
        if subcategory.contains("汽车") && amountCNY >= 1500 {
            return true
        }
        return false
    }

    mutating func setFixed(_ fixed: Bool) {
        var tokens = tags
            .split(whereSeparator: { $0 == "," || $0 == " " })
            .map(String.init)
            .filter { $0 != "#fixed" && $0 != "#daily" && $0 != "固定" && $0 != "日常" }
        tokens.append(fixed ? "#fixed" : "#daily")
        tags = tokens.joined(separator: ",")
    }

    var displayTags: String {
        tags.split(whereSeparator: { $0 == "," || $0 == " " })
            .map(String.init)
            .filter { $0 != "#fixed" && $0 != "#daily" }
            .joined(separator: " · ")
    }
}

/// Real-time & Historical Date FX Rate Service (auto-fetches exact transaction date's FX to CNY).
enum FXRates {
    static let fallbackDefaults: [String: Double] = [
        "CNY": 1.0,
        "HKD": 0.926,
        "USD": 7.24,
        "JPY": 0.048,
        "EUR": 7.82,
        "GBP": 9.15,
        "SGD": 5.38,
    ]

    private static let dateCacheKey = "ledger.fxDateCache.v1"
    private static let latestCacheKey = "ledger.fxLatestCache.v1"

    static func cachedRate(for currency: String, date: String? = nil) -> Double {
        let code = currency.uppercased()
        if code == "CNY" { return 1.0 }
        if let date, !date.isEmpty,
           let dateMap = UserDefaults.standard.dictionary(forKey: dateCacheKey) as? [String: Double],
           let exact = dateMap["\(code)@\(date)"] {
            return exact
        }
        if let latestMap = UserDefaults.standard.dictionary(forKey: latestCacheKey) as? [String: Double],
           let latest = latestMap[code] {
            return latest
        }
        return fallbackDefaults[code] ?? 1.0
    }

    /// Queries the official FX rate to CNY on `date` (`YYYY-MM-DD`), falling back to live spot rate and local cache.
    static func fetchRate(for currency: String, date: String) async -> Double {
        let code = currency.uppercased()
        if code == "CNY" { return 1.0 }

        let cleanDate = date.trimmingCharacters(in: .whitespacesAndNewlines)
        if !cleanDate.isEmpty,
           let dateMap = UserDefaults.standard.dictionary(forKey: dateCacheKey) as? [String: Double],
           let exact = dateMap["\(code)@\(cleanDate)"] {
            return exact
        }

        let today = DateFormatters.todayString()
        let pathSegment = (cleanDate.isEmpty || cleanDate >= today) ? "latest" : cleanDate

        // 1. Primary: Frankfurter historical / daily rate API (no API key required)
        if let url = URL(string: "https://api.frankfurter.dev/v1/\(pathSegment)?base=\(code)&symbols=CNY") {
            var req = URLRequest(url: url)
            req.timeoutInterval = 8
            if let (data, resp) = try? await URLSession.shared.data(for: req),
               let http = resp as? HTTPURLResponse, (200..<300).contains(http.statusCode),
               let json = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
               let rates = json["rates"] as? [String: Any],
               let cny = (rates["CNY"] as? NSNumber)?.doubleValue, cny > 0 {
                let rounded = (cny * 10000).rounded() / 10000
                storeCachedRate(rounded, currency: code, date: cleanDate.isEmpty ? today : cleanDate)
                return rounded
            }
        }

        // 2. Secondary fallback: open.er-api.com spot rate
        if let url = URL(string: "https://open.er-api.com/v6/latest/\(code)") {
            var req = URLRequest(url: url)
            req.timeoutInterval = 8
            if let (data, resp) = try? await URLSession.shared.data(for: req),
               let http = resp as? HTTPURLResponse, (200..<300).contains(http.statusCode),
               let json = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
               let rates = json["rates"] as? [String: Any],
               let cny = (rates["CNY"] as? NSNumber)?.doubleValue, cny > 0 {
                let rounded = (cny * 10000).rounded() / 10000
                storeCachedRate(rounded, currency: code, date: cleanDate.isEmpty ? today : cleanDate)
                return rounded
            }
        }

        return cachedRate(for: code, date: cleanDate)
    }

    private static func storeCachedRate(_ rate: Double, currency: String, date: String) {
        var dateMap = (UserDefaults.standard.dictionary(forKey: dateCacheKey) as? [String: Double]) ?? [:]
        dateMap["\(currency)@\(date)"] = rate
        // Keep dictionary bounded
        if dateMap.count > 400 {
            let keysToKeep = dateMap.keys.sorted().suffix(300)
            var trimmed: [String: Double] = [:]
            for k in keysToKeep { trimmed[k] = dateMap[k] }
            dateMap = trimmed
        }
        UserDefaults.standard.set(dateMap, forKey: dateCacheKey)

        var latestMap = (UserDefaults.standard.dictionary(forKey: latestCacheKey) as? [String: Double]) ?? [:]
        latestMap[currency] = rate
        UserDefaults.standard.set(latestMap, forKey: latestCacheKey)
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

    static func daysInMonth(_ yearMonth: String) -> Int {
        let parts = yearMonth.split(separator: "-")
        guard parts.count == 2, let y = Int(parts[0]), let m = Int(parts[1]) else { return 30 }
        var comps = DateComponents()
        comps.year = y
        comps.month = m
        comps.day = 1
        let cal = Calendar(identifier: .gregorian)
        guard let date = cal.date(from: comps),
              let range = cal.range(of: .day, in: .month, for: date) else { return 30 }
        return range.count
    }

    static func previousYearMonth(of yearMonth: String) -> String {
        let parts = yearMonth.split(separator: "-")
        guard parts.count == 2, let y = Int(parts[0]), let m = Int(parts[1]) else { return yearMonth }
        if m == 1 {
            return String(format: "%04d-12", y - 1)
        } else {
            return String(format: "%04d-%02d", y, m - 1)
        }
    }

    static func friendlyDayHeader(_ dateStr: String) -> String {
        guard let d = dateOnly.date(from: dateStr) else { return dateStr }
        let cal = Calendar(identifier: .gregorian)
        let m = cal.component(.month, from: d)
        let day = cal.component(.day, from: d)
        let wd = cal.component(.weekday, from: d)
        let names = ["周日", "周一", "周二", "周三", "周四", "周五", "周六"]
        let wName = names[max(0, min(6, wd - 1))]
        return "\(m)月\(day)日 \(wName)"
    }

    static func greeting(for date: Date = Date()) -> String {
        let hour = Calendar.current.component(.hour, from: date)
        switch hour {
        case 5..<12: return "早安，Phoebe"
        case 12..<18: return "下午好，Phoebe"
        default: return "晚上好，Phoebe"
        }
    }
}

extension Double {
    func rounded2() -> Double {
        (self * 100).rounded() / 100
    }

    var moneyString: String {
        String(format: "%.2f", self)
    }

    var compactMoney: String {
        let formatter = NumberFormatter()
        formatter.numberStyle = .decimal
        formatter.maximumFractionDigits = 0
        return formatter.string(from: NSNumber(value: self.rounded())) ?? String(format: "%.0f", self)
    }

    var splitMoneyParts: (intPart: String, decPart: String) {
        let absVal = abs(self)
        let whole = Int(absVal)
        let frac = Int(((absVal - Double(whole)) * 100).rounded()) % 100
        let formatter = NumberFormatter()
        formatter.numberStyle = .decimal
        formatter.maximumFractionDigits = 0
        let intStr = formatter.string(from: NSNumber(value: whole)) ?? "\(whole)"
        return (intStr, String(format: ".%02d", frac))
    }
}
