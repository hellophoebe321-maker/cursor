import Foundation
import SwiftUI

struct SubcategoryStat: Identifiable, Hashable {
    var id: String { "\(category)|\(subcategory)" }
    let category: String
    let subcategory: String
    let shortName: String
    let emoji: String
    let amountCNY: Double
    let count: Int
    let hasFixed: Bool
    let shareOfTotal: Double
    let shareOfParent: Double
}

struct MajorCategoryStat: Identifiable, Hashable {
    var id: String { category }
    let category: String
    let icon: String
    let amountCNY: Double
    let count: Int
    let shareOfTotal: Double
    let subcategories: [SubcategoryStat]
}

struct MonthlyAnalytics {
    let yearMonth: String
    let prevYearMonth: String
    let daysInMonth: Int
    let activeDayLimit: Int
    let totalCNY: Double
    let fixedTotalCNY: Double
    let sameDayDeltaCNY: Double
    let hasPreviousData: Bool
    let dailyAverageCNY: Double
    let prevDailyAverageCNY: Double
    let currentCumulative: [Double]   // length = activeDayLimit
    let previousCumulative: [Double]  // length = daysInMonth (resampled/padded to daysInMonth for smooth x-axis alignment)
    let majorCategories: [MajorCategoryStat]
    let flatSubcategories: [SubcategoryStat]
}

struct AnnualSubcategoryYoY: Identifiable, Hashable {
    var id: String { "\(category)|\(subcategory)" }
    let category: String
    let subcategory: String
    let shortName: String
    let emoji: String
    let currentCNY: Double
    let previousCNY: Double
    let yoyPercent: Int?
}

struct AnnualCategoryYoY: Identifiable, Hashable {
    var id: String { category }
    let category: String
    let icon: String
    let currentCNY: Double
    let previousCNY: Double
    let yoyPercent: Int?
    let subcategories: [AnnualSubcategoryYoY]
}

struct AnnualAnalytics {
    let year: Int
    let prevYear: Int
    let activeMonthLimit: Int
    let totalCNY: Double
    let prevTotalCNY: Double
    let fixedTotalCNY: Double
    let yoyDeltaCNY: Double
    let yoyPercent: Int?
    let hasPreviousYearData: Bool
    let dailyAverageCNY: Double
    let prevDailyAverageCNY: Double
    let currentMonthlyCumulative: [Double]   // length = activeMonthLimit (1..12)
    let previousMonthlyCumulative: [Double]  // length = 12
    let categoryYoY: [AnnualCategoryYoY]
    let peakMonth: (month: Int, amountCNY: Double, topSubcategory: String)?
    let largestSingleExpense: Transaction?
    let frequencySummaryText: String
    let totalExpenseCount: Int
}

@MainActor
final class LedgerStore: ObservableObject {
    @Published var transactions: [Transaction] = []
    @Published var folderName: String = "未绑定（本地已就绪）"
    @Published var isICloudBound: Bool = false
    @Published var statusMessage: String = ""
    @Published var excludeFixed: Bool {
        didSet {
            UserDefaults.standard.set(excludeFixed, forKey: Self.excludeFixedKey)
        }
    }
    @Published var apiKey: String {
        didSet {
            UserDefaults.standard.set(apiKey, forKey: Self.apiKeyStorageKey)
        }
    }
    @Published var apiBaseURL: String {
        didSet {
            UserDefaults.standard.set(apiBaseURL, forKey: Self.apiBaseURLStorageKey)
        }
    }
    @Published var apiModel: String {
        didSet {
            UserDefaults.standard.set(apiModel, forKey: Self.apiModelStorageKey)
        }
    }

    private static let bookmarkKey = "ledger.icloudFolderBookmark"
    private static let excludeFixedKey = "ledger.excludeFixed"
    private static let apiKeyStorageKey = "ledger.deepseekApiKey"
    private static let apiBaseURLStorageKey = "ledger.deepseekBaseURL"
    private static let apiModelStorageKey = "ledger.deepseekModel"
    private static let seededKey = "ledger.didSeedHistoricalCSV.v1"
    private static let fileName = "ledger.csv"

    init() {
        if UserDefaults.standard.object(forKey: Self.excludeFixedKey) == nil {
            self.excludeFixed = true
        } else {
            self.excludeFixed = UserDefaults.standard.bool(forKey: Self.excludeFixedKey)
        }
        self.apiKey = UserDefaults.standard.string(forKey: Self.apiKeyStorageKey) ?? ""
        self.apiBaseURL = UserDefaults.standard.string(forKey: Self.apiBaseURLStorageKey) ?? "https://api.deepseek.com"
        self.apiModel = UserDefaults.standard.string(forKey: Self.apiModelStorageKey) ?? "deepseek-chat"
        load()
    }

    // MARK: - Folder Bookmark (iCloud Drive or Files)

    func setFolder(url: URL) {
        let accessed = url.startAccessingSecurityScopedResource()
        defer { if accessed { url.stopAccessingSecurityScopedResource() } }
        do {
            let bookmark = try url.bookmarkData(
                options: [],
                includingResourceValuesForKeys: nil,
                relativeTo: nil
            )
            UserDefaults.standard.set(bookmark, forKey: Self.bookmarkKey)
            folderName = url.lastPathComponent
            isICloudBound = true

            let targetFile = url.appendingPathComponent(Self.fileName)
            if FileManager.default.fileExists(atPath: targetFile.path),
               let text = try? String(contentsOf: targetFile, encoding: .utf8) {
                let decoded = CSVCodec.decode(text)
                if !decoded.isEmpty {
                    // Merge with any local records so nothing is ever lost
                    mergeTransactions(decoded)
                    save()
                    statusMessage = "已同步 \(folderName)（共 \(transactions.count) 笔）"
                    return
                }
            }
            // Folder doesn't have non-empty ledger.csv yet -> write current ledger there
            save()
            statusMessage = "已绑定并同步到 \(folderName)（共 \(transactions.count) 笔）"
        } catch {
            statusMessage = "绑定文件夹失败：\(error.localizedDescription)"
        }
    }

    func clearFolder() {
        UserDefaults.standard.removeObject(forKey: Self.bookmarkKey)
        folderName = "未绑定（本地已就绪）"
        isICloudBound = false
        load()
    }

    private func resolveFolderURL() -> URL? {
        guard let data = UserDefaults.standard.data(forKey: Self.bookmarkKey) else { return nil }
        var isStale = false
        guard let url = try? URL(
            resolvingBookmarkData: data,
            options: [],
            relativeTo: nil,
            bookmarkDataIsStale: &isStale
        ) else {
            return nil
        }
        if isStale {
            let accessed = url.startAccessingSecurityScopedResource()
            defer { if accessed { url.stopAccessingSecurityScopedResource() } }
            if let refreshed = try? url.bookmarkData(options: [], includingResourceValuesForKeys: nil, relativeTo: nil) {
                UserDefaults.standard.set(refreshed, forKey: Self.bookmarkKey)
            }
        }
        return url
    }

    private var localFallbackURL: URL {
        let docs = FileManager.default.urls(for: .documentDirectory, in: .userDomainMask).first!
        return docs.appendingPathComponent(Self.fileName)
    }

    // MARK: - Load, Auto-Seed & Save

    func load() {
        if let folder = resolveFolderURL() {
            folderName = folder.lastPathComponent
            isICloudBound = true
            let accessed = folder.startAccessingSecurityScopedResource()
            defer { if accessed { folder.stopAccessingSecurityScopedResource() } }
            let fileURL = folder.appendingPathComponent(Self.fileName)
            if let text = try? String(contentsOf: fileURL, encoding: .utf8) {
                let decoded = CSVCodec.decode(text)
                if !decoded.isEmpty {
                    transactions = decoded.sorted { $0.sortKey > $1.sortKey }
                    statusMessage = "已同步 \(transactions.count) 笔账单"
                    return
                }
            }
        } else {
            isICloudBound = false
        }

        if let text = try? String(contentsOf: localFallbackURL, encoding: .utf8) {
            let decoded = CSVCodec.decode(text)
            if !decoded.isEmpty {
                transactions = decoded.sorted { $0.sortKey > $1.sortKey }
                statusMessage = "已载入 \(transactions.count) 笔账单"
                return
            }
        }

        // Auto-seed from bundled historical seed_ledger.csv if local/iCloud is empty
        if let seedURL = Bundle.main.url(forResource: "seed_ledger", withExtension: "csv"),
           let seedText = try? String(contentsOf: seedURL, encoding: .utf8) {
            let seeded = CSVCodec.decode(seedText)
            if !seeded.isEmpty {
                transactions = seeded.sorted { $0.sortKey > $1.sortKey }
                UserDefaults.standard.set(true, forKey: Self.seededKey)
                save()
                statusMessage = "已自动载入历史账单 \(transactions.count) 笔"
            }
        }
    }

    func save() {
        let sorted = transactions.sorted { $0.sortKey > $1.sortKey }
        transactions = sorted
        let csv = CSVCodec.encode(sorted)

        try? csv.write(to: localFallbackURL, atomically: true, encoding: .utf8)

        if let folder = resolveFolderURL() {
            let accessed = folder.startAccessingSecurityScopedResource()
            defer { if accessed { folder.stopAccessingSecurityScopedResource() } }
            let fileURL = folder.appendingPathComponent(Self.fileName)
            do {
                try csv.write(to: fileURL, atomically: true, encoding: .utf8)
            } catch {
                statusMessage = "写入 iCloud 失败：\(error.localizedDescription)"
            }
        }
    }

    private func mergeTransactions(_ incoming: [Transaction]) {
        var byId: [String: Transaction] = [:]
        for tx in transactions { byId[tx.id] = tx }
        for tx in incoming { byId[tx.id] = tx }
        transactions = Array(byId.values).sorted { $0.sortKey > $1.sortKey }
    }

    // MARK: - CRUD & Live FX Refresh

    func add(_ items: [Transaction]) {
        guard !items.isEmpty else { return }
        transactions.insert(contentsOf: items, at: 0)
        save()
        statusMessage = "已记下 \(items.count) 笔"
    }

    func update(_ item: Transaction) {
        if let idx = transactions.firstIndex(where: { $0.id == item.id }) {
            transactions[idx] = item
            save()
        }
    }

    func delete(_ item: Transaction) {
        transactions.removeAll { $0.id == item.id }
        save()
    }

    /// Enriches non-CNY drafts with exact transaction-date FX rate from live API.
    func enrichWithLiveFX(_ drafts: [Transaction]) async -> [Transaction] {
        var enriched: [Transaction] = []
        enriched.reserveCapacity(drafts.count)
        for var tx in drafts {
            let code = tx.currency.uppercased()
            if code == "CNY" {
                tx.fxToCNY = 1.0
                tx.amountCNY = tx.amount.rounded2()
            } else {
                let rate = await FXRates.fetchRate(for: code, date: tx.date)
                tx.fxToCNY = rate
                tx.amountCNY = (tx.amount * rate).rounded2()
            }
            enriched.append(tx)
        }
        return enriched
    }

    // MARK: - One-time CSV Import / Export

    func importCSV(from url: URL) -> (added: Int, skipped: Int) {
        let accessed = url.startAccessingSecurityScopedResource()
        defer { if accessed { url.stopAccessingSecurityScopedResource() } }
        guard let text = try? String(contentsOf: url, encoding: .utf8) else {
            statusMessage = "读取 CSV 失败"
            return (0, 0)
        }
        let incoming = CSVCodec.decode(text)
        let existingIds = Set(transactions.map(\.id))
        var added = 0
        var skipped = 0
        for tx in incoming {
            if existingIds.contains(tx.id) {
                skipped += 1
            } else {
                transactions.append(tx)
                added += 1
            }
        }
        save()
        statusMessage = "导入完成：新增 \(added) 条，跳过重复 \(skipped) 条"
        return (added, skipped)
    }

    func exportCSVToTemp() -> URL? {
        let csv = CSVCodec.encode(transactions)
        let stamp = DateFormatters.todayString().replacingOccurrences(of: "-", with: "")
        let url = FileManager.default.temporaryDirectory.appendingPathComponent("ledger-\(stamp).csv")
        try? csv.write(to: url, atomically: true, encoding: .utf8)
        return url
    }

    // MARK: - Period Lists

    var availableMonths: [String] {
        let months = Set(transactions.map(\.yearMonth))
        let current = DateFormatters.currentYearMonth()
        return Array(months.union([current])).sorted(by: >)
    }

    var availableYears: [Int] {
        let yrs = Set(transactions.compactMap { Int($0.yearString) })
        let curYear = Calendar.current.component(.year, from: Date())
        return Array(yrs.union([curYear])).sorted(by: >)
    }

    var defaultDisplayMonth: String {
        let current = DateFormatters.currentYearMonth()
        if transactions.contains(where: { $0.yearMonth == current }) {
            return current
        }
        return transactions.first?.yearMonth ?? current
    }

    func filteredTransactions(in month: String, searchText: String = "") -> [Transaction] {
        let query = searchText.trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
        let base = query.isEmpty
            ? transactions.filter { $0.yearMonth == month }
            : transactions.filter { tx in
                let hay = "\(tx.description) \(tx.category) \(tx.subcategory) \(tx.note) \(tx.tags) \(tx.date)".lowercased()
                return hay.contains(query)
            }
        return base.filter { tx in
            if excludeFixed && tx.isFixed { return false }
            return true
        }
    }

    // MARK: - Monthly Analytics (Cumulative Curve + Major/Sub Categories)

    func monthlyAnalytics(for month: String) -> MonthlyAnalytics {
        let prevMonth = DateFormatters.previousYearMonth(of: month)
        let days = DateFormatters.daysInMonth(month)
        let prevDays = DateFormatters.daysInMonth(prevMonth)

        let monthExpensesAll = transactions.filter { $0.yearMonth == month && $0.type == .expense }
        let fixedTotal = monthExpensesAll.filter(\.isFixed).reduce(0.0) { $0 + $1.amountCNY }.rounded2()

        let activeExpenses = monthExpensesAll.filter { !excludeFixed || !$0.isFixed }
        let prevExpenses = transactions.filter {
            $0.yearMonth == prevMonth && $0.type == .expense && (!excludeFixed || !$0.isFixed)
        }

        let currentYM = DateFormatters.currentYearMonth()
        let todayDay = Calendar.current.component(.day, from: Date())
        let maxRecordedDay = activeExpenses.map(\.dayOfMonth).max() ?? 1
        let activeDayLimit: Int
        if month == currentYM {
            activeDayLimit = min(days, max(todayDay, maxRecordedDay))
        } else {
            activeDayLimit = days
        }

        // Daily buckets (1...days)
        var curDaily = Array(repeating: 0.0, count: days)
        for tx in activeExpenses {
            let idx = min(max(tx.dayOfMonth - 1, 0), days - 1)
            curDaily[idx] += tx.amountCNY
        }

        var curCum: [Double] = []
        curCum.reserveCapacity(activeDayLimit)
        var acc = 0.0
        for d in 0..<activeDayLimit {
            acc += curDaily[d]
            curCum.append(acc.rounded2())
        }

        var prevDaily = Array(repeating: 0.0, count: prevDays)
        for tx in prevExpenses {
            let idx = min(max(tx.dayOfMonth - 1, 0), prevDays - 1)
            prevDaily[idx] += tx.amountCNY
        }
        var rawPrevCum: [Double] = []
        var pAcc = 0.0
        for d in 0..<prevDays {
            pAcc += prevDaily[d]
            rawPrevCum.append(pAcc.rounded2())
        }

        // Align previous month cumulative array to `days` length for day-by-day curve comparison
        var alignedPrevCum: [Double] = []
        alignedPrevCum.reserveCapacity(days)
        for d in 0..<days {
            if rawPrevCum.isEmpty {
                alignedPrevCum.append(0)
            } else {
                let pIdx = min(d, rawPrevCum.count - 1)
                alignedPrevCum.append(rawPrevCum[pIdx])
            }
        }

        let totalCNY = curCum.last ?? 0
        let prevSameDayCNY = activeDayLimit > 0 && activeDayLimit <= alignedPrevCum.count
            ? alignedPrevCum[activeDayLimit - 1]
            : (alignedPrevCum.last ?? 0)
        let prevFullTotal = rawPrevCum.last ?? 0

        let dailyAvg = (totalCNY / Double(max(1, activeDayLimit))).rounded2()
        let prevDailyAvg = (prevFullTotal / Double(max(1, prevDays))).rounded2()

        // Major & Subcategory breakdowns
        let denom = max(totalCNY, 0.01)
        var byMajor: [String: [Transaction]] = [:]
        for tx in activeExpenses {
            byMajor[tx.category, default: []].append(tx)
        }

        var majorStats: [MajorCategoryStat] = []
        var allSubs: [SubcategoryStat] = []

        for (cat, items) in byMajor {
            let catSum = items.reduce(0.0) { $0 + $1.amountCNY }.rounded2()
            var bySub: [String: [Transaction]] = [:]
            for tx in items {
                bySub[tx.subcategory, default: []].append(tx)
            }
            let subStats: [SubcategoryStat] = bySub.map { (sub, sItems) in
                let sSum = sItems.reduce(0.0) { $0 + $1.amountCNY }.rounded2()
                let sample = sItems[0]
                return SubcategoryStat(
                    category: cat,
                    subcategory: sub,
                    shortName: sample.shortSubcategoryName,
                    emoji: sample.emoji,
                    amountCNY: sSum,
                    count: sItems.count,
                    hasFixed: sItems.contains(where: \.isFixed),
                    shareOfTotal: sSum / denom,
                    shareOfParent: sSum / max(catSum, 0.01)
                )
            }.sorted { $0.amountCNY > $1.amountCNY }

            allSubs.append(contentsOf: subStats)
            majorStats.append(MajorCategoryStat(
                category: cat,
                icon: CategoryDefinition.majorIcons[cat] ?? subStats.first?.emoji ?? "📁",
                amountCNY: catSum,
                count: items.count,
                shareOfTotal: catSum / denom,
                subcategories: subStats
            ))
        }

        majorStats.sort { $0.amountCNY > $1.amountCNY }
        allSubs.sort { $0.amountCNY > $1.amountCNY }

        return MonthlyAnalytics(
            yearMonth: month,
            prevYearMonth: prevMonth,
            daysInMonth: days,
            activeDayLimit: activeDayLimit,
            totalCNY: totalCNY,
            fixedTotalCNY: fixedTotal,
            sameDayDeltaCNY: (totalCNY - prevSameDayCNY).rounded2(),
            hasPreviousData: !prevExpenses.isEmpty,
            dailyAverageCNY: dailyAvg,
            prevDailyAverageCNY: prevDailyAvg,
            currentCumulative: curCum,
            previousCumulative: alignedPrevCum,
            majorCategories: majorStats,
            flatSubcategories: allSubs
        )
    }

    // MARK: - Annual Review Analytics (YoY Comparison)

    func annualAnalytics(for year: Int) -> AnnualAnalytics {
        let prevYear = year - 1
        let yearStr = String(year)
        let prevYearStr = String(prevYear)

        let yearExpensesAll = transactions.filter { $0.yearString == yearStr && $0.type == .expense }
        let fixedTotal = yearExpensesAll.filter(\.isFixed).reduce(0.0) { $0 + $1.amountCNY }.rounded2()

        let curExpenses = yearExpensesAll.filter { !excludeFixed || !$0.isFixed }
        let prevExpenses = transactions.filter {
            $0.yearString == prevYearStr && $0.type == .expense && (!excludeFixed || !$0.isFixed)
        }

        let nowYear = Calendar.current.component(.year, from: Date())
        let nowMonth = Calendar.current.component(.month, from: Date())
        let maxRecordedMonth = curExpenses.map(\.monthOfYear).max() ?? 1
        let activeMonthLimit = (year == nowYear) ? min(12, max(nowMonth, maxRecordedMonth)) : 12

        var curMonthly = Array(repeating: 0.0, count: 12)
        for tx in curExpenses {
            curMonthly[min(max(tx.monthOfYear - 1, 0), 11)] += tx.amountCNY
        }
        var curCum: [Double] = []
        var cAcc = 0.0
        for m in 0..<activeMonthLimit {
            cAcc += curMonthly[m]
            curCum.append(cAcc.rounded2())
        }

        var prevMonthly = Array(repeating: 0.0, count: 12)
        for tx in prevExpenses {
            prevMonthly[min(max(tx.monthOfYear - 1, 0), 11)] += tx.amountCNY
        }
        var prevCum: [Double] = []
        var pAcc = 0.0
        for m in 0..<12 {
            pAcc += prevMonthly[m]
            prevCum.append(pAcc.rounded2())
        }

        let totalCNY = curCum.last ?? 0
        let prevSameMonthCNY = activeMonthLimit > 0 ? prevCum[min(activeMonthLimit - 1, 11)] : 0
        let prevFullCNY = prevCum.last ?? 0

        let yoyDelta = (totalCNY - prevSameMonthCNY).rounded2()
        let yoyPct: Int? = prevSameMonthCNY > 1
            ? Int(((totalCNY - prevSameMonthCNY) / prevSameMonthCNY * 100).rounded())
            : nil

        // Elapsed days for accurate daily average
        let daysElapsed: Int
        if year == nowYear {
            let startOfYear = Calendar.current.date(from: DateComponents(year: year, month: 1, day: 1)) ?? Date()
            let diffDays = Calendar.current.dateComponents([.day], from: startOfYear, to: Date()).day ?? 1
            daysElapsed = max(1, min(366, diffDays + 1))
        } else {
            daysElapsed = (year % 4 == 0) ? 366 : 365
        }
        let prevYearDays = (prevYear % 4 == 0) ? 366 : 365

        let dailyAvg = (totalCNY / Double(daysElapsed)).rounded2()
        let prevDailyAvg = (prevFullCNY / Double(prevYearDays)).rounded2()

        // Major & Subcategory YoY
        let allMajorNames = Set(curExpenses.map(\.category)).union(prevExpenses.map(\.category))
        var catYoYs: [AnnualCategoryYoY] = []

        for cat in allMajorNames {
            let cItems = curExpenses.filter { $0.category == cat }
            let pItems = prevExpenses.filter { $0.category == cat }
            let cSum = cItems.reduce(0.0) { $0 + $1.amountCNY }.rounded2()
            let pSum = pItems.reduce(0.0) { $0 + $1.amountCNY }.rounded2()
            guard cSum > 0 || pSum > 0 else { continue }

            let pct: Int? = pSum > 1 ? Int(((cSum - pSum) / pSum * 100).rounded()) : nil

            let subNames = Set(cItems.map(\.subcategory)).union(pItems.map(\.subcategory))
            let subYoYs: [AnnualSubcategoryYoY] = subNames.compactMap { sub in
                let cs = cItems.filter { $0.subcategory == sub }
                let ps = pItems.filter { $0.subcategory == sub }
                let cv = cs.reduce(0.0) { $0 + $1.amountCNY }.rounded2()
                let pv = ps.reduce(0.0) { $0 + $1.amountCNY }.rounded2()
                guard cv > 0 || pv > 0 else { return nil }
                let sample = cs.first ?? ps.first
                let sPct: Int? = pv > 1 ? Int(((cv - pv) / pv * 100).rounded()) : nil
                return AnnualSubcategoryYoY(
                    category: cat,
                    subcategory: sub,
                    shortName: sample?.shortSubcategoryName ?? sub,
                    emoji: sample?.emoji ?? "🧾",
                    currentCNY: cv,
                    previousCNY: pv,
                    yoyPercent: sPct
                )
            }.sorted { $0.currentCNY > $1.currentCNY }

            catYoYs.append(AnnualCategoryYoY(
                category: cat,
                icon: CategoryDefinition.majorIcons[cat] ?? subYoYs.first?.emoji ?? "📁",
                currentCNY: cSum,
                previousCNY: pSum,
                yoyPercent: pct,
                subcategories: subYoYs
            ))
        }
        catYoYs.sort { $0.currentCNY > $1.currentCNY }

        // Highlights
        var peakMonth: (month: Int, amountCNY: Double, topSubcategory: String)? = nil
        if let maxEntry = curMonthly.enumerated().max(by: { $0.element < $1.element }), maxEntry.element > 0 {
            let mNum = maxEntry.offset + 1
            let mTxs = curExpenses.filter { $0.monthOfYear == mNum }
            var subSums: [String: Double] = [:]
            for t in mTxs { subSums[t.shortSubcategoryName, default: 0] += t.amountCNY }
            let topSub = subSums.max(by: { $0.value < $1.value })?.key ?? ""
            peakMonth = (mNum, maxEntry.element.rounded2(), topSub)
        }

        let largestSingle = curExpenses.max(by: { $0.amountCNY < $1.amountCNY })

        var freqBySub: [String: Int] = [:]
        for t in curExpenses {
            freqBySub[t.shortSubcategoryName, default: 0] += 1
        }
        let top3Freq = freqBySub.sorted { $0.value > $1.value }.prefix(3)
        let freqText = top3Freq.isEmpty
            ? "暂无记录"
            : top3Freq.map { "\($0.key) \($0.value) 笔" }.joined(separator: " · ")

        return AnnualAnalytics(
            year: year,
            prevYear: prevYear,
            activeMonthLimit: activeMonthLimit,
            totalCNY: totalCNY,
            prevTotalCNY: prevFullCNY,
            fixedTotalCNY: fixedTotal,
            yoyDeltaCNY: yoyDelta,
            yoyPercent: yoyPct,
            hasPreviousYearData: !prevExpenses.isEmpty,
            dailyAverageCNY: dailyAvg,
            prevDailyAverageCNY: prevDailyAvg,
            currentMonthlyCumulative: curCum,
            previousMonthlyCumulative: prevCum,
            categoryYoY: catYoYs,
            peakMonth: peakMonth,
            largestSingleExpense: largestSingle,
            frequencySummaryText: freqText,
            totalExpenseCount: curExpenses.count
        )
    }
}
