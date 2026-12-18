import SwiftUI

struct TransactionsView: View {
    @EnvironmentObject private var store: LedgerStore

    @State private var selectedMonth: String = DateFormatters.currentYearMonth()
    @State private var searchText: String = ""
    @State private var editingTx: Transaction?
    @State private var showingNewSheet = false

    private var filtered: [Transaction] {
        let base = searchText.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty
            ? store.transactions(in: selectedMonth)
            : store.transactions.filter { tx in
                let hay = "\(tx.description) \(tx.category) \(tx.subcategory) \(tx.note) \(tx.tags) \(tx.date)".lowercased()
                return hay.contains(searchText.lowercased())
            }
        return base
    }

    var body: some View {
        NavigationStack {
            List {
                // Monthly summary header
                Section {
                    HStack {
                        Picker("月份", selection: $selectedMonth) {
                            ForEach(store.availableMonths, id: \.self) { m in
                                Text(m).tag(m)
                            }
                        }
                        .labelsHidden()

                        Spacer()

                        let sum = store.monthlySummary(for: selectedMonth)
                        VStack(alignment: .trailing, spacing: 2) {
                            Text("支出 ¥\(sum.expenseCNY.moneyString)")
                                .font(.subheadline.bold())
                            if sum.incomeCNY > 0 {
                                Text("收入 ¥\(sum.incomeCNY.moneyString)")
                                    .font(.caption)
                                    .foregroundStyle(.green)
                            }
                        }
                    }
                }

                // Transactions list
                Section(header: Text("共 \(filtered.count) 笔")) {
                    ForEach(filtered) { tx in
                        Button {
                            editingTx = tx
                        } label: {
                            HStack(spacing: 12) {
                                VStack(alignment: .leading, spacing: 3) {
                                    HStack(spacing: 6) {
                                        Text(tx.subcategory)
                                            .font(.subheadline.bold())
                                        if !tx.description.isEmpty {
                                            Text(tx.description)
                                                .font(.subheadline)
                                                .foregroundStyle(.secondary)
                                                .lineLimit(1)
                                        }
                                    }
                                    HStack(spacing: 6) {
                                        Text("\(tx.date) \(tx.time)")
                                            .font(.caption)
                                            .foregroundStyle(.secondary)
                                        if !tx.tags.isEmpty {
                                            Text(tx.tags)
                                                .font(.caption2)
                                                .padding(.horizontal, 5)
                                                .padding(.vertical, 1)
                                                .background(Color.secondary.opacity(0.15))
                                                .clipShape(Capsule())
                                        }
                                    }
                                }
                                Spacer()
                                VStack(alignment: .trailing, spacing: 2) {
                                    Text("\(tx.type == .expense ? "-" : "+")¥\(tx.amountCNY.moneyString)")
                                        .font(.subheadline.bold())
                                        .foregroundStyle(tx.type == .expense ? Color.primary : Color.green)
                                    if tx.currency != "CNY" {
                                        Text("\(tx.currency) \(tx.amount.moneyString)")
                                            .font(.caption2)
                                            .foregroundStyle(.secondary)
                                    }
                                }
                            }
                        }
                        .foregroundStyle(.primary)
                        .swipeActions(edge: .trailing) {
                            Button(role: .destructive) {
                                store.delete(tx)
                            } label: {
                                Label("删除", systemImage: "trash")
                            }
                        }
                    }
                }
            }
            .searchable(text: $searchText, prompt: "搜索描述、分类、标签")
            .navigationTitle("流水")
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button {
                        showingNewSheet = true
                    } label: {
                        Image(systemName: "plus")
                    }
                }
            }
            .sheet(item: $editingTx) { tx in
                TransactionEditorSheet(transaction: tx, isNew: false) { updated in
                    store.update(updated)
                }
            }
            .sheet(isPresented: $showingNewSheet) {
                TransactionEditorSheet(transaction: Transaction(), isNew: true) { created in
                    store.add([created])
                }
            }
            .onAppear {
                if store.transactions(in: selectedMonth).isEmpty,
                   let latest = store.transactions.first?.yearMonth {
                    selectedMonth = latest
                }
            }
        }
    }
}

struct TransactionEditorSheet: View {
    @Environment(\.dismiss) private var dismiss
    @State var transaction: Transaction
    let isNew: Bool
    let onSave: (Transaction) -> Void

    @State private var amountText: String = ""

    var body: some View {
        NavigationStack {
            Form {
                Picker("类型", selection: $transaction.type) {
                    ForEach(TransactionType.allCases) { t in
                        Text(t.label).tag(t)
                    }
                }
                .pickerStyle(.segmented)

                HStack {
                    Picker("币种", selection: $transaction.currency) {
                        ForEach(["CNY", "HKD", "USD", "JPY", "EUR", "GBP", "SGD"], id: \.self) { c in
                            Text(c).tag(c)
                        }
                    }
                    .labelsHidden()
                    TextField("金额", text: $amountText)
                        .keyboardType(.decimalPad)
                        .multilineTextAlignment(.trailing)
                }

                Picker("分类", selection: Binding(
                    get: { "\(transaction.category)|\(transaction.subcategory)" },
                    set: { newVal in
                        let parts = newVal.split(separator: "|", maxSplits: 1).map(String.init)
                        if parts.count == 2 {
                            transaction.category = parts[0]
                            transaction.subcategory = parts[1]
                        }
                    }
                )) {
                    ForEach(CategoryDefinition.all) { def in
                        Text("\(def.category) · \(def.subcategory)").tag(def.id)
                    }
                }

                TextField("描述", text: $transaction.description)
                TextField("日期 (YYYY-MM-DD)", text: $transaction.date)
                TextField("时间 (HH:mm)", text: $transaction.time)
                TextField("备注", text: $transaction.note)
                TextField("标签", text: $transaction.tags)
            }
            .navigationTitle(isNew ? "手动记一笔" : "编辑账单")
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("取消") { dismiss() }
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button("保存") {
                        let amt = Double(amountText) ?? transaction.amount
                        let fx = FXRates.defaultRate(for: transaction.currency)
                        transaction.amount = amt
                        transaction.fxToCNY = fx
                        transaction.amountCNY = (amt * fx).rounded2()
                        onSave(transaction)
                        dismiss()
                    }
                }
            }
            .onAppear {
                amountText = transaction.amount > 0 ? String(transaction.amount) : ""
            }
        }
    }
}
