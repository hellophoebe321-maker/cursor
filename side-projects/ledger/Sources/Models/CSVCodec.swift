import Foundation

enum CSVCodec {
    static let header = "id,date,time,type,currency,amount,fx_to_cny,amount_cny,category,subcategory,description,source,note,link_id,tags"

    static func encode(_ transactions: [Transaction]) -> String {
        var lines: [String] = [header]
        lines.reserveCapacity(transactions.count + 1)
        for tx in transactions {
            let fields: [String] = [
                tx.id,
                tx.date,
                tx.time,
                tx.type.rawValue,
                tx.currency,
                formatNumber(tx.amount),
                formatRate(tx.fxToCNY),
                formatNumber(tx.amountCNY),
                tx.category,
                tx.subcategory,
                tx.description,
                tx.source,
                tx.note,
                tx.linkId,
                tx.tags,
            ]
            lines.append(fields.map(escape).joined(separator: ","))
        }
        return lines.joined(separator: "\n") + "\n"
    }

    static func decode(_ content: String) -> [Transaction] {
        // Normalize UTF-8 BOM and CRLF ("\r\n" is a single Swift Character grapheme cluster!)
        let normalized = content
            .replacingOccurrences(of: "\u{FEFF}", with: "")
            .replacingOccurrences(of: "\r\n", with: "\n")
            .replacingOccurrences(of: "\r", with: "\n")

        let rows = parseCSVRows(normalized)
        guard !rows.isEmpty else { return [] }

        let firstRow = rows[0].map { $0.trimmingCharacters(in: .whitespacesAndNewlines).lowercased() }
        let hasHeader = firstRow.contains("amount") && firstRow.contains("date")
        let dataRows = hasHeader ? Array(rows.dropFirst()) : rows

        var result: [Transaction] = []
        result.reserveCapacity(dataRows.count)

        for cols in dataRows {
            guard cols.count >= 11 else { continue }
            func col(_ idx: Int) -> String {
                idx < cols.count ? cols[idx].trimmingCharacters(in: .whitespacesAndNewlines) : ""
            }
            let id = col(0).isEmpty ? UUID().uuidString : col(0)
            let date = col(1)
            guard !date.isEmpty else { continue }
            let time = col(2)
            let type = TransactionType(rawValue: col(3).lowercased()) ?? .expense
            let currency = col(4).isEmpty ? "CNY" : col(4).uppercased()
            let amount = Double(col(5)) ?? 0
            let fx = Double(col(6)) ?? FXRates.cachedRate(for: currency, date: date)
            let amountCNY = Double(col(7)) ?? (amount * fx).rounded2()
            let category = col(8).isEmpty ? "生活" : col(8)
            let subcategory = col(9).isEmpty ? "🍽️ 餐饮" : col(9)
            let description = col(10)
            let source = col(11)
            let note = col(12)
            let linkId = col(13)
            let tags = col(14)

            result.append(Transaction(
                id: id,
                date: date,
                time: time,
                type: type,
                currency: currency,
                amount: amount,
                fxToCNY: fx,
                amountCNY: amountCNY,
                category: category,
                subcategory: subcategory,
                description: description,
                source: source,
                note: note,
                linkId: linkId,
                tags: tags
            ))
        }
        return result
    }

    private static func formatNumber(_ value: Double) -> String {
        let rounded = value.rounded2()
        if rounded == rounded.rounded() {
            return String(format: "%.1f", rounded)
        }
        return String(format: "%.2f", rounded)
    }

    private static func formatRate(_ value: Double) -> String {
        let r4 = (value * 10000).rounded() / 10000
        if r4 == r4.rounded() {
            return String(format: "%.1f", r4)
        }
        return String(format: "%.4f", r4).replacingOccurrences(of: #"0+$"#, with: "", options: .regularExpression)
    }

    private static func escape(_ field: String) -> String {
        if field.contains(",") || field.contains("\"") || field.contains("\n") || field.contains("\r") {
            let escaped = field.replacingOccurrences(of: "\"", with: "\"\"")
            return "\"\(escaped)\""
        }
        return field
    }

    private static func parseCSVRows(_ text: String) -> [[String]] {
        var rows: [[String]] = []
        var currentRow: [String] = []
        var currentField = ""
        var inQuotes = false
        var iterator = text.makeIterator()

        while let ch = iterator.next() {
            if inQuotes {
                if ch == "\"" {
                    if let next = iterator.next() {
                        if next == "\"" {
                            currentField.append("\"")
                        } else if next == "," {
                            inQuotes = false
                            currentRow.append(currentField)
                            currentField = ""
                        } else if next.isNewline {
                            inQuotes = false
                            currentRow.append(currentField)
                            currentField = ""
                            if !currentRow.allSatisfy({ $0.isEmpty }) {
                                rows.append(currentRow)
                            }
                            currentRow = []
                        } else {
                            inQuotes = false
                            currentField.append(next)
                        }
                    } else {
                        inQuotes = false
                    }
                } else {
                    currentField.append(ch)
                }
            } else {
                if ch == "\"" && currentField.isEmpty {
                    inQuotes = true
                } else if ch == "," {
                    currentRow.append(currentField)
                    currentField = ""
                } else if ch.isNewline {
                    currentRow.append(currentField)
                    currentField = ""
                    if !currentRow.allSatisfy({ $0.isEmpty }) {
                        rows.append(currentRow)
                    }
                    currentRow = []
                } else {
                    currentField.append(ch)
                }
            }
        }

        if !currentField.isEmpty || !currentRow.isEmpty {
            currentRow.append(currentField)
            if !currentRow.allSatisfy({ $0.isEmpty }) {
                rows.append(currentRow)
            }
        }
        return rows
    }
}
