import Foundation
import SwiftUI

@MainActor
final class LedgerStore: ObservableObject {
    @Published var transactions: [Transaction] = []
    @Published var folderName: String = "未选择（当前存本地）"
    @Published var statusMessage: String = ""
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
    private static let apiKeyStorageKey = "ledger.deepseekApiKey"
    private static let apiBaseURLStorageKey = "ledger.deepseekBaseURL"
    private static let apiModelStorageKey = "ledger.deepseekModel"
    private static let fileName = "ledger.csv"

    init() {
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
            load()
            // If folder didn't have ledger.csv yet, persist current transactions there
            if !FileManager.default.fileExists(atPath: url.appendingPathComponent(Self.fileName).path) && !transactions.isEmpty {
                save()
            }
            statusMessage = "已绑定文件夹：\(folderName)"
        } catch {
            statusMessage = "绑定文件夹失败：\(error.localizedDescription)"
        }
    }

    func clearFolder() {
        UserDefaults.standard.removeObject(forKey: Self.bookmarkKey)
        folderName = "未选择（当前存本地）"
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

    // MARK: - Load & Save

    func load() {
        if let folder = resolveFolderURL() {
            folderName = folder.lastPathComponent
            let accessed = folder.startAccessingSecurityScopedResource()
            defer { if accessed { folder.stopAccessingSecurityScopedResource() } }
            let fileURL = folder.appendingPathComponent(Self.fileName)
            if let text = try? String(contentsOf: fileURL, encoding: .utf8) {
                transactions = CSVCodec.decode(text).sorted { $0.sortKey > $1.sortKey }
                statusMessage = "已从 \(folderName) 载入 \(transactions.count) 条"
                return
            }
        }

        if let text = try? String(contentsOf: localFallbackURL, encoding: .utf8) {
            transactions = CSVCodec.decode(text).sorted { $0.sortKey > $1.sortKey }
            statusMessage = "已载入本地 \(transactions.count) 条"
        }
    }

    func save() {
        let sorted = transactions.sorted { $0.sortKey > $1.sortKey }
        transactions = sorted
        let csv = CSVCodec.encode(sorted)

        // Always keep a local mirror
        try? csv.write(to: localFallbackURL, atomically: true, encoding: .utf8)

        if let folder = resolveFolderURL() {
            let accessed = folder.startAccessingSecurityScopedResource()
            defer { if accessed { folder.stopAccessingSecurityScopedResource() } }
            let fileURL = folder.appendingPathComponent(Self.fileName)
            do {
                try csv.write(to: fileURL, atomically: true, encoding: .utf8)
            } catch {
                statusMessage = "写入 iCloud 文件夹失败：\(error.localizedDescription)"
            }
        }
    }

    // MARK: - CRUD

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

    // MARK: - One-time CSV Import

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

    // MARK: - Stats Helpers

    var availableMonths: [String] {
        let months = Set(transactions.map(\.yearMonth))
        let current = DateFormatters.currentYearMonth()
        return Array(months.union([current])).sorted(by: >)
    }

    func transactions(in month: String) -> [Transaction] {
        transactions.filter { $0.yearMonth == month }
    }

    func monthlySummary(for month: String) -> (expenseCNY: Double, incomeCNY: Double, count: Int) {
        let items = transactions(in: month)
        let exp = items.filter { $0.type == .expense }.reduce(0) { $0 + $1.amountCNY }
        let inc = items.filter { $0.type == .income }.reduce(0) { $0 + $1.amountCNY }
        return (exp.rounded2(), inc.rounded2(), items.count)
    }
}
