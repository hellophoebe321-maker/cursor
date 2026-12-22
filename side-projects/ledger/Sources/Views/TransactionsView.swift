import SwiftUI

// MARK: - Shared small components

struct ExcludeFixedToggle: View {
    @Binding var isOn: Bool
    var body: some View {
        Button {
            withAnimation(.easeInOut(duration: 0.18)) { isOn.toggle() }
        } label: {
            HStack(spacing: 6) {
                ZStack(alignment: isOn ? .trailing : .leading) {
                    Capsule().fill(isOn ? LedgerTheme.ink : LedgerTheme.subtleFill)
                        .frame(width: 28, height: 16)
                    Circle().fill(isOn ? Color.white : LedgerTheme.muted)
                        .frame(width: 12, height: 12)
                        .padding(2)
                }
                Text("不含固定支出")
                    .font(.system(size: 11, weight: .semibold))
                    .foregroundStyle(LedgerTheme.ink)
            }
        }
        .buttonStyle(.plain)
    }
}

struct DeltaBadge: View {
    let text: String
    let isGood: Bool
    var body: some View {
        Text(text)
            .font(.system(size: 11, weight: .semibold).monospacedDigit())
            .foregroundStyle(isGood ? LedgerTheme.green : LedgerTheme.coral)
            .padding(.horizontal, 8)
            .padding(.vertical, 3)
            .background(Capsule().fill(isGood ? LedgerTheme.greenSoft : LedgerTheme.coralSoft))
    }
}

struct FixedTag: View {
    var body: some View {
        Text("固定")
            .font(.system(size: 9, weight: .semibold))
            .foregroundStyle(LedgerTheme.amber)
            .padding(.horizontal, 5)
            .padding(.vertical, 1)
            .background(RoundedRectangle(cornerRadius: 4).fill(LedgerTheme.amberSoft))
    }
}

struct EmojiSquare: View {
    let emoji: String
    var body: some View {
        Text(emoji)
            .font(.system(size: 14))
            .frame(width: 30, height: 30)
            .background(RoundedRectangle(cornerRadius: 9, style: .continuous).fill(LedgerTheme.subtleFill))
    }
}

struct BigAmount: View {
    let value: Double
    var body: some View {
        let parts = value.splitMoneyParts
        HStack(alignment: .firstTextBaseline, spacing: 0) {
            Text("¥\(parts.intPart)")
                .font(.system(size: 24, weight: .bold).monospacedDigit())
            Text(parts.decPart)
                .font(.system(size: 14, weight: .semibold).monospacedDigit())
                .opacity(0.4)
        }
        .foregroundStyle(LedgerTheme.ink)
    }
}

struct MiniKPI: View {
    let label: String
    let value: String
    var muted: Bool = false
    var body: some View {
        VStack(alignment: .trailing, spacing: 1) {
            Text(label).font(.system(size: 10)).foregroundStyle(LedgerTheme.muted)
            Text(value)
                .font(.system(size: 13, weight: .bold).monospacedDigit())
                .foregroundStyle(muted ? LedgerTheme.muted : LedgerTheme.ink)
        }
    }
}

/// Dual cumulative line chart with scrubbing (current solid + area, previous dashed).
struct CumulativeDualLineChart: View {
    let current: [Double]
    let previous: [Double]
    let totalSlots: Int
    @Binding var activeIndex: Int?

    var body: some View {
        GeometryReader { geo in
            let w = geo.size.width
            let h = geo.size.height
            let padT: CGFloat = 6
            let padB: CGFloat = 4
            let maxV = max((current + previous).max() ?? 1, 1) * 1.06
            let slots = max(totalSlots - 1, 1)
            let xOf: (Int) -> CGFloat = { CGFloat($0) / CGFloat(slots) * w }
            let yOf: (Double) -> CGFloat = { h - padB - CGFloat($0 / maxV) * (h - padT - padB) }

            ZStack {
                Path { p in
                    p.move(to: CGPoint(x: 0, y: h - padB))
                    p.addLine(to: CGPoint(x: w, y: h - padB))
                }
                .stroke(LedgerTheme.hairline, lineWidth: 1)

                Path { p in
                    p.move(to: CGPoint(x: 0, y: h / 2))
                    p.addLine(to: CGPoint(x: w, y: h / 2))
                }
                .stroke(LedgerTheme.hairline, style: StrokeStyle(lineWidth: 0.7, dash: [2, 3]))

                if !current.isEmpty {
                    Path { p in
                        p.move(to: CGPoint(x: 0, y: h - padB))
                        for (i, v) in current.enumerated() { p.addLine(to: CGPoint(x: xOf(i), y: yOf(v))) }
                        p.addLine(to: CGPoint(x: xOf(current.count - 1), y: h - padB))
                        p.closeSubpath()
                    }
                    .fill(LedgerTheme.ink.opacity(0.07))
                }

                if !previous.isEmpty {
                    Path { p in
                        for (i, v) in previous.enumerated() {
                            let pt = CGPoint(x: xOf(i), y: yOf(v))
                            if i == 0 { p.move(to: pt) } else { p.addLine(to: pt) }
                        }
                    }
                    .stroke(Color(red: 0.68, green: 0.66, blue: 0.63), style: StrokeStyle(lineWidth: 1.5, lineCap: .round, dash: [3.5, 3.5]))
                }

                if !current.isEmpty {
                    Path { p in
                        for (i, v) in current.enumerated() {
                            let pt = CGPoint(x: xOf(i), y: yOf(v))
                            if i == 0 { p.move(to: pt) } else { p.addLine(to: pt) }
                        }
                    }
                    .stroke(LedgerTheme.ink, style: StrokeStyle(lineWidth: 2.2, lineCap: .round, lineJoin: .round))
                }

                let idx = min(max(activeIndex ?? (current.count - 1), 0), totalSlots - 1)
                let gx = xOf(idx)
                Path { p in
                    p.move(to: CGPoint(x: gx, y: padT))
                    p.addLine(to: CGPoint(x: gx, y: h - padB))
                }
                .stroke(LedgerTheme.hairline, lineWidth: 1)

                if idx < previous.count {
                    Circle().fill(Color(red: 0.68, green: 0.66, blue: 0.63))
                        .frame(width: 5, height: 5)
                        .position(x: gx, y: yOf(previous[idx]))
                }
                if idx < current.count {
                    Circle().fill(LedgerTheme.ink)
                        .overlay(Circle().stroke(Color.white, lineWidth: 1.5))
                        .frame(width: 8, height: 8)
                        .position(x: gx, y: yOf(current[idx]))
                }
            }
            .contentShape(Rectangle())
            .gesture(
                DragGesture(minimumDistance: 0)
                    .onChanged { v in
                        let ratio = min(max(v.location.x / max(w, 1), 0), 1)
                        activeIndex = Int((ratio * CGFloat(slots)).rounded())
                    }
                    .onEnded { _ in activeIndex = nil }
            )
        }
    }
}

// MARK: - Stats Root

struct TransactionsView: View {
    @EnvironmentObject private var store: LedgerStore

    enum Period { case month, year }
    enum Pane { case category, list }
    enum CatMode { case group, sub }

    @State private var period: Period = .month
    @State private var pane: Pane = .category
    @State private var catMode: CatMode = .group
    @State private var selectedMonth: String = ""
    @State private var selectedYear: Int = Calendar.current.component(.year, from: Date())
    @State private var expandedGroup: String?
    @State private var expandedAnnualGroup: String?
    @State private var monthScrub: Int?
    @State private var yearScrub: Int?
    @State private var editingTx: Transaction?
    @State private var showingNewSheet = false

    var body: some View {
        ScrollView(showsIndicators: false) {
            VStack(spacing: 10) {
                header
                if period == .month {
                    monthlyContent
                } else {
                    annualContent
                }
            }
            .padding(.horizontal, 14)
            .padding(.top, 8)
            .padding(.bottom, 96)
        }
        .onAppear {
            if selectedMonth.isEmpty { selectedMonth = store.defaultDisplayMonth }
        }
        .sheet(item: $editingTx) { tx in
            TransactionEditorSheet(transaction: tx, isNew: false, onSave: { store.update($0) }, onDelete: { store.delete($0) })
        }
        .sheet(isPresented: $showingNewSheet) {
            TransactionEditorSheet(transaction: Transaction(), isNew: true, onSave: { store.add([$0]) })
        }
    }

    // MARK: Header

    private var header: some View {
        HStack {
            HStack(spacing: 2) {
                periodButton("月度", .month)
                periodButton("年度回顾", .year)
            }
            .padding(2)
            .frostedCard(cornerRadius: 99, strong: false)

            Spacer()

            HStack(spacing: 6) {
                stepButton("chevron.left") { step(-1) }
                Text(period == .month ? selectedMonth.replacingOccurrences(of: "-", with: ".") : String(selectedYear))
                    .font(.system(size: 13, weight: .bold).monospacedDigit())
                    .foregroundStyle(LedgerTheme.ink)
                stepButton("chevron.right") { step(1) }
            }
        }
    }

    private func periodButton(_ title: String, _ p: Period) -> some View {
        Button {
            withAnimation(.easeInOut(duration: 0.18)) { period = p }
        } label: {
            Text(title)
                .font(.system(size: 11, weight: .semibold))
                .foregroundStyle(period == p ? Color.white : LedgerTheme.muted)
                .padding(.horizontal, 12)
                .padding(.vertical, 5)
                .background(Capsule().fill(period == p ? LedgerTheme.ink : Color.clear))
        }
        .buttonStyle(.plain)
    }

    private func stepButton(_ icon: String, action: @escaping () -> Void) -> some View {
        Button(action: action) {
            Image(systemName: icon)
                .font(.system(size: 10, weight: .bold))
                .foregroundStyle(LedgerTheme.ink)
                .frame(width: 24, height: 24)
                .frostedCard(cornerRadius: 12, strong: false)
        }
        .buttonStyle(.plain)
    }

    /// delta = -1 older, +1 newer
    private func step(_ delta: Int) {
        if period == .month {
            let months = store.availableMonths // desc
            guard let i = months.firstIndex(of: selectedMonth) else { return }
            let ni = i - delta
            if ni >= 0 && ni < months.count { selectedMonth = months[ni] }
            monthScrub = nil
        } else {
            let years = store.availableYears
            guard let i = years.firstIndex(of: selectedYear) else { return }
            let ni = i - delta
            if ni >= 0 && ni < years.count { selectedYear = years[ni] }
            yearScrub = nil
        }
    }

    // MARK: Monthly

    @ViewBuilder
    private var monthlyContent: some View {
        let a = store.monthlyAnalytics(for: selectedMonth.isEmpty ? store.defaultDisplayMonth : selectedMonth)

        VStack(alignment: .leading, spacing: 10) {
            HStack {
                ExcludeFixedToggle(isOn: $store.excludeFixed)
                Spacer()
                if a.hasPreviousData {
                    DeltaBadge(
                        text: "同期 \(a.sameDayDeltaCNY <= 0 ? "-" : "+")¥\(abs(a.sameDayDeltaCNY).compactMoney)",
                        isGood: a.sameDayDeltaCNY <= 0
                    )
                }
            }

            HStack(alignment: .bottom) {
                VStack(alignment: .leading, spacing: 4) {
                    BigAmount(value: a.totalCNY)
                    Text(store.excludeFixed ? "已剔除固定 ¥\(a.fixedTotalCNY.compactMoney)" : "含固定 ¥\(a.fixedTotalCNY.compactMoney)")
                        .font(.system(size: 11).monospacedDigit())
                        .foregroundStyle(LedgerTheme.muted)
                }
                Spacer()
                HStack(spacing: 12) {
                    MiniKPI(label: "日均", value: "¥\(String(format: "%.1f", a.dailyAverageCNY))")
                    Rectangle().fill(LedgerTheme.hairline).frame(width: 1, height: 20)
                    MiniKPI(label: "上月日均", value: "¥\(String(format: "%.1f", a.prevDailyAverageCNY))", muted: true)
                }
            }

            VStack(spacing: 4) {
                HStack {
                    legend(solid: true, title: "本月累计")
                    legend(solid: false, title: "上月累计")
                    Spacer()
                    Text(monthReadout(a))
                        .font(.system(size: 10.5, weight: .medium).monospacedDigit())
                        .foregroundStyle(LedgerTheme.muted)
                }
                CumulativeDualLineChart(
                    current: a.currentCumulative,
                    previous: a.previousCumulative,
                    totalSlots: a.daysInMonth,
                    activeIndex: $monthScrub
                )
                .frame(height: 100)
                HStack {
                    Text("1日"); Spacer(); Text("10日"); Spacer(); Text("20日"); Spacer(); Text("\(a.daysInMonth)日")
                }
                .font(.system(size: 10).monospacedDigit())
                .foregroundStyle(LedgerTheme.muted)
            }
        }
        .padding(14)
        .frostedCard(cornerRadius: 20)

        // Pane switcher
        HStack(spacing: 2) {
            paneButton("分类", .category)
            paneButton("流水", .list)
        }
        .padding(2)
        .frostedCard(cornerRadius: 99, strong: false)

        if pane == .category {
            categoryCard(a)
        } else {
            transactionList
        }
    }

    private func monthReadout(_ a: MonthlyAnalytics) -> String {
        let idx = min(max(monthScrub ?? (a.currentCumulative.count - 1), 0), a.daysInMonth - 1)
        let prev = idx < a.previousCumulative.count ? a.previousCumulative[idx] : 0
        if idx < a.currentCumulative.count {
            return "\(idx + 1)日: ¥\(a.currentCumulative[idx].compactMoney) vs ¥\(prev.compactMoney)"
        }
        return "\(idx + 1)日: 上月 ¥\(prev.compactMoney)"
    }

    private func legend(solid: Bool, title: String) -> some View {
        HStack(spacing: 4) {
            if solid {
                Capsule().fill(LedgerTheme.ink).frame(width: 10, height: 2)
            } else {
                Path { p in p.move(to: .zero); p.addLine(to: CGPoint(x: 10, y: 0)) }
                    .stroke(LedgerTheme.muted, style: StrokeStyle(lineWidth: 1, dash: [2, 2]))
                    .frame(width: 10, height: 1)
            }
            Text(title)
                .font(.system(size: 10.5, weight: solid ? .medium : .regular))
                .foregroundStyle(solid ? LedgerTheme.ink : LedgerTheme.muted)
        }
        .padding(.trailing, 8)
    }

    private func paneButton(_ title: String, _ p: Pane) -> some View {
        Button {
            withAnimation(.easeInOut(duration: 0.18)) { pane = p }
        } label: {
            Text(title)
                .font(.system(size: 11, weight: .semibold))
                .foregroundStyle(pane == p ? Color.white : LedgerTheme.muted)
                .frame(maxWidth: .infinity)
                .padding(.vertical, 6)
                .background(Capsule().fill(pane == p ? LedgerTheme.ink : Color.clear))
        }
        .buttonStyle(.plain)
    }

    // MARK: Category card (大类 / 小类)

    private func categoryCard(_ a: MonthlyAnalytics) -> some View {
        VStack(spacing: 4) {
            HStack {
                Text(catMode == .group ? "点击大类展开小类" : "全部小类排行")
                    .font(.system(size: 11))
                    .foregroundStyle(LedgerTheme.muted)
                Spacer()
                HStack(spacing: 0) {
                    catModeButton("按大类", .group)
                    catModeButton("小类 Top", .sub)
                }
                .padding(2)
                .background(RoundedRectangle(cornerRadius: 8).fill(LedgerTheme.subtleFill))
            }
            .padding(.horizontal, 4)
            .padding(.bottom, 4)

            Divider().overlay(LedgerTheme.hairline)

            if a.majorCategories.isEmpty {
                Text("本月暂无支出记录")
                    .font(.system(size: 12))
                    .foregroundStyle(LedgerTheme.muted)
                    .padding(.vertical, 20)
            } else if catMode == .group {
                let top = a.majorCategories.first?.amountCNY ?? 1
                ForEach(Array(a.majorCategories.enumerated()), id: \.element.id) { idx, g in
                    VStack(spacing: 0) {
                        Button {
                            withAnimation(.easeInOut(duration: 0.18)) {
                                expandedGroup = (expandedGroup == g.category) ? nil : g.category
                            }
                        } label: {
                            barRow(
                                emoji: g.icon,
                                title: g.category,
                                suffix: "(\(g.subcategories.count)) \(expandedGroup == g.category ? "▾" : "▸")",
                                amount: g.amountCNY,
                                ratio: g.amountCNY / max(top, 0.01),
                                share: g.shareOfTotal,
                                barColor: idx == 0 ? LedgerTheme.ink : LedgerTheme.coral,
                                fixed: false
                            )
                        }
                        .buttonStyle(.plain)

                        if expandedGroup == g.category {
                            VStack(spacing: 6) {
                                ForEach(g.subcategories) { s in
                                    HStack(spacing: 6) {
                                        Text(s.emoji).font(.system(size: 12))
                                        Text(s.shortName).font(.system(size: 12))
                                        if s.hasFixed { FixedTag() }
                                        Spacer()
                                        Text("¥\(String(format: "%.1f", s.amountCNY))")
                                            .font(.system(size: 12, weight: .medium).monospacedDigit())
                                        Text("\(Int((s.shareOfParent * 100).rounded()))%")
                                            .font(.system(size: 10).monospacedDigit())
                                            .foregroundStyle(LedgerTheme.muted)
                                            .frame(width: 30, alignment: .trailing)
                                    }
                                    .foregroundStyle(LedgerTheme.ink)
                                }
                            }
                            .padding(.leading, 12)
                            .overlay(alignment: .leading) {
                                Rectangle().fill(LedgerTheme.hairline).frame(width: 1.5)
                            }
                            .padding(.leading, 40)
                            .padding(.trailing, 4)
                            .padding(.vertical, 6)
                        }
                    }
                }
            } else {
                let top = a.flatSubcategories.first?.amountCNY ?? 1
                ForEach(Array(a.flatSubcategories.enumerated()), id: \.element.id) { idx, s in
                    barRow(
                        emoji: s.emoji,
                        title: s.shortName,
                        suffix: s.category,
                        amount: s.amountCNY,
                        ratio: s.amountCNY / max(top, 0.01),
                        share: s.shareOfTotal,
                        barColor: s.hasFixed ? LedgerTheme.amber : (idx == 0 ? LedgerTheme.ink : LedgerTheme.coral),
                        fixed: s.hasFixed
                    )
                }
            }
        }
        .padding(10)
        .frostedCard(cornerRadius: 18)
    }

    private func catModeButton(_ title: String, _ m: CatMode) -> some View {
        Button {
            withAnimation(.easeInOut(duration: 0.15)) { catMode = m }
        } label: {
            Text(title)
                .font(.system(size: 10, weight: .semibold))
                .foregroundStyle(catMode == m ? LedgerTheme.ink : LedgerTheme.muted)
                .padding(.horizontal, 8)
                .padding(.vertical, 3)
                .background(RoundedRectangle(cornerRadius: 6).fill(catMode == m ? Color.white : Color.clear))
        }
        .buttonStyle(.plain)
    }

    private func barRow(emoji: String, title: String, suffix: String, amount: Double, ratio: Double, share: Double, barColor: Color, fixed: Bool) -> some View {
        HStack(spacing: 10) {
            EmojiSquare(emoji: emoji)
            VStack(spacing: 4) {
                HStack(spacing: 4) {
                    Text(title).font(.system(size: 13, weight: .semibold))
                    Text(suffix).font(.system(size: 10)).foregroundStyle(LedgerTheme.muted)
                    if fixed { FixedTag() }
                    Spacer()
                    Text("¥\(String(format: "%.1f", amount))")
                        .font(.system(size: 13, weight: .semibold).monospacedDigit())
                }
                .foregroundStyle(LedgerTheme.ink)
                HStack(spacing: 8) {
                    GeometryReader { geo in
                        ZStack(alignment: .leading) {
                            Capsule().fill(LedgerTheme.subtleFill)
                            Capsule().fill(barColor).frame(width: geo.size.width * CGFloat(min(max(ratio, 0), 1)))
                        }
                    }
                    .frame(height: 4)
                    Text("\(Int((share * 100).rounded()))%")
                        .font(.system(size: 10).monospacedDigit())
                        .foregroundStyle(LedgerTheme.muted)
                        .frame(width: 30, alignment: .trailing)
                }
            }
        }
        .padding(.horizontal, 4)
        .padding(.vertical, 6)
        .contentShape(Rectangle())
    }

    // MARK: Transaction list

    @ViewBuilder
    private var transactionList: some View {
        let items = store.filteredTransactions(in: selectedMonth)
        let grouped = Dictionary(grouping: items, by: \.date)
        let days = grouped.keys.sorted(by: >)

        HStack {
            Text("共 \(items.count) 笔")
                .font(.system(size: 11))
                .foregroundStyle(LedgerTheme.muted)
            Spacer()
            Button {
                showingNewSheet = true
            } label: {
                Label("手动记一笔", systemImage: "plus")
                    .font(.system(size: 11, weight: .semibold))
                    .foregroundStyle(LedgerTheme.ink)
            }
            .buttonStyle(.plain)
        }
        .padding(.horizontal, 4)

        if days.isEmpty {
            Text("本月暂无记录")
                .font(.system(size: 12))
                .foregroundStyle(LedgerTheme.muted)
                .padding(.vertical, 30)
        }

        ForEach(days, id: \.self) { day in
            let dayItems = (grouped[day] ?? []).sorted { $0.sortKey > $1.sortKey }
            let daySum = dayItems.filter { $0.type == .expense }.reduce(0.0) { $0 + $1.amountCNY }
            VStack(spacing: 4) {
                HStack {
                    Text(DateFormatters.friendlyDayHeader(day))
                    Spacer()
                    Text("¥\(daySum.moneyString)").monospacedDigit()
                }
                .font(.system(size: 11, weight: .medium))
                .foregroundStyle(LedgerTheme.muted)
                .padding(.horizontal, 4)

                VStack(spacing: 0) {
                    ForEach(Array(dayItems.enumerated()), id: \.element.id) { idx, tx in
                        Button { editingTx = tx } label: { txRow(tx) }
                            .buttonStyle(.plain)
                            .contextMenu {
                                Button(role: .destructive) { store.delete(tx) } label: {
                                    Label("删除", systemImage: "trash")
                                }
                            }
                        if idx < dayItems.count - 1 {
                            Divider().overlay(LedgerTheme.hairline)
                        }
                    }
                }
                .frostedCard(cornerRadius: 18)
            }
        }
    }

    private func txRow(_ tx: Transaction) -> some View {
        HStack(spacing: 10) {
            EmojiSquare(emoji: tx.emoji)
            VStack(alignment: .leading, spacing: 2) {
                HStack(spacing: 5) {
                    Text(tx.description.isEmpty ? tx.shortSubcategoryName : tx.description)
                        .font(.system(size: 13, weight: .semibold))
                        .lineLimit(1)
                    if tx.isFixed { FixedTag() }
                }
                Text("\(tx.category) · \(tx.shortSubcategoryName) · \(tx.time)")
                    .font(.system(size: 10))
                    .foregroundStyle(LedgerTheme.muted)
            }
            Spacer()
            VStack(alignment: .trailing, spacing: 1) {
                Text("\(tx.type == .expense ? "-" : "+")¥\(tx.amountCNY.moneyString)")
                    .font(.system(size: 13, weight: .semibold).monospacedDigit())
                    .foregroundStyle(tx.type == .expense ? LedgerTheme.ink : LedgerTheme.green)
                if tx.currency != "CNY" {
                    Text("\(tx.currency) \(tx.amount.moneyString)")
                        .font(.system(size: 10).monospacedDigit())
                        .foregroundStyle(LedgerTheme.muted)
                }
            }
        }
        .foregroundStyle(LedgerTheme.ink)
        .padding(.horizontal, 12)
        .padding(.vertical, 9)
        .contentShape(Rectangle())
    }

    // MARK: Annual review

    @ViewBuilder
    private var annualContent: some View {
        let a = store.annualAnalytics(for: selectedYear)

        VStack(alignment: .leading, spacing: 10) {
            HStack {
                ExcludeFixedToggle(isOn: $store.excludeFixed)
                Spacer()
                if a.hasPreviousYearData {
                    let pctText = a.yoyPercent.map { " (\($0 > 0 ? "+" : "")\($0)%)" } ?? ""
                    DeltaBadge(
                        text: "较\(a.prevYear)同期 \(a.yoyDeltaCNY <= 0 ? "-" : "+")¥\(abs(a.yoyDeltaCNY).compactMoney)\(pctText)",
                        isGood: a.yoyDeltaCNY <= 0
                    )
                }
            }

            HStack(alignment: .bottom) {
                VStack(alignment: .leading, spacing: 4) {
                    BigAmount(value: a.totalCNY)
                    Text(store.excludeFixed ? "已剔除全年固定 ¥\(a.fixedTotalCNY.compactMoney)" : "含全年固定 ¥\(a.fixedTotalCNY.compactMoney)")
                        .font(.system(size: 11).monospacedDigit())
                        .foregroundStyle(LedgerTheme.muted)
                }
                Spacer()
                HStack(spacing: 12) {
                    MiniKPI(label: "今年日均", value: "¥\(String(format: "%.1f", a.dailyAverageCNY))")
                    Rectangle().fill(LedgerTheme.hairline).frame(width: 1, height: 20)
                    MiniKPI(label: "\(a.prevYear) 日均", value: "¥\(String(format: "%.1f", a.prevDailyAverageCNY))", muted: true)
                }
            }

            VStack(spacing: 4) {
                HStack {
                    legend(solid: true, title: "\(a.year)")
                    legend(solid: false, title: "\(a.prevYear)")
                    Spacer()
                    Text(yearReadout(a))
                        .font(.system(size: 10.5, weight: .medium).monospacedDigit())
                        .foregroundStyle(LedgerTheme.muted)
                }
                CumulativeDualLineChart(
                    current: a.currentMonthlyCumulative,
                    previous: a.previousMonthlyCumulative,
                    totalSlots: 12,
                    activeIndex: $yearScrub
                )
                .frame(height: 96)
                HStack {
                    Text("1月"); Spacer(); Text("4月"); Spacer(); Text("8月"); Spacer(); Text("12月")
                }
                .font(.system(size: 10).monospacedDigit())
                .foregroundStyle(LedgerTheme.muted)
            }
        }
        .padding(14)
        .frostedCard(cornerRadius: 20)

        // Category YoY
        VStack(spacing: 4) {
            HStack {
                Text("大类同比（点行展开小类）")
                Spacer()
                Text("今年 / 较去年")
            }
            .font(.system(size: 11))
            .foregroundStyle(LedgerTheme.muted)
            .padding(.horizontal, 4)
            .padding(.bottom, 4)

            Divider().overlay(LedgerTheme.hairline)

            let top = a.categoryYoY.first?.currentCNY ?? 1
            ForEach(a.categoryYoY) { c in
                VStack(spacing: 0) {
                    Button {
                        withAnimation(.easeInOut(duration: 0.18)) {
                            expandedAnnualGroup = (expandedAnnualGroup == c.category) ? nil : c.category
                        }
                    } label: {
                        HStack(spacing: 10) {
                            EmojiSquare(emoji: c.icon)
                            VStack(spacing: 4) {
                                HStack(spacing: 4) {
                                    Text(c.category).font(.system(size: 13, weight: .semibold))
                                    Text(expandedAnnualGroup == c.category ? "▾" : "▸")
                                        .font(.system(size: 10))
                                        .foregroundStyle(LedgerTheme.muted)
                                    Spacer()
                                    Text("¥\(c.currentCNY.compactMoney)")
                                        .font(.system(size: 13, weight: .semibold).monospacedDigit())
                                    yoyChip(c.yoyPercent)
                                }
                                .foregroundStyle(LedgerTheme.ink)
                                GeometryReader { geo in
                                    ZStack(alignment: .leading) {
                                        Capsule().fill(LedgerTheme.subtleFill)
                                        Capsule().fill(LedgerTheme.ink)
                                            .frame(width: geo.size.width * CGFloat(min(c.currentCNY / max(top, 0.01), 1)))
                                    }
                                }
                                .frame(height: 4)
                            }
                        }
                        .padding(.horizontal, 4)
                        .padding(.vertical, 6)
                        .contentShape(Rectangle())
                    }
                    .buttonStyle(.plain)

                    if expandedAnnualGroup == c.category {
                        VStack(spacing: 6) {
                            ForEach(c.subcategories) { s in
                                HStack(spacing: 6) {
                                    Text("\(s.emoji) \(s.shortName)").font(.system(size: 11.5))
                                    Spacer()
                                    Text("¥\(s.currentCNY.compactMoney)")
                                        .font(.system(size: 11.5, weight: .medium).monospacedDigit())
                                    Text(s.yoyPercent.map { "\($0 > 0 ? "+" : "")\($0)%" } ?? "新增")
                                        .font(.system(size: 10.5, weight: .semibold).monospacedDigit())
                                        .foregroundStyle((s.yoyPercent ?? 1) <= 0 ? LedgerTheme.green : LedgerTheme.coral)
                                        .frame(width: 42, alignment: .trailing)
                                }
                                .foregroundStyle(LedgerTheme.ink)
                            }
                        }
                        .padding(.leading, 12)
                        .overlay(alignment: .leading) {
                            Rectangle().fill(LedgerTheme.hairline).frame(width: 1.5)
                        }
                        .padding(.leading, 40)
                        .padding(.trailing, 4)
                        .padding(.vertical, 6)
                    }
                }
            }
        }
        .padding(10)
        .frostedCard(cornerRadius: 18)

        // Highlights
        VStack(spacing: 0) {
            if let peak = a.peakMonth {
                highlightRow(emoji: "📅", title: "开销最高月份", sub: "\(peak.month)月 · 主要在\(peak.topSubcategory)", value: "¥\(String(format: "%.1f", peak.amountCNY))")
                Divider().overlay(LedgerTheme.hairline)
            }
            if let big = a.largestSingleExpense {
                highlightRow(
                    emoji: big.emoji,
                    title: "单笔最高",
                    sub: "\(String(big.date.dropFirst(5)).replacingOccurrences(of: "-", with: ".")) · \(big.category) · \(big.description.isEmpty ? big.shortSubcategoryName : big.description)",
                    value: "¥\(String(format: "%.1f", big.amountCNY))"
                )
                Divider().overlay(LedgerTheme.hairline)
            }
            highlightRow(emoji: "🧾", title: "年度高频记录", sub: a.frequencySummaryText, value: "共 \(a.totalExpenseCount) 笔", mutedValue: true)
        }
        .frostedCard(cornerRadius: 18)
    }

    private func yearReadout(_ a: AnnualAnalytics) -> String {
        let idx = min(max(yearScrub ?? (a.currentMonthlyCumulative.count - 1), 0), 11)
        let prev = idx < a.previousMonthlyCumulative.count ? a.previousMonthlyCumulative[idx] : 0
        if idx < a.currentMonthlyCumulative.count {
            return "\(idx + 1)月累计: ¥\(a.currentMonthlyCumulative[idx].compactMoney) vs ¥\(prev.compactMoney)"
        }
        return "\(idx + 1)月: \(a.prevYear) ¥\(prev.compactMoney)"
    }

    private func yoyChip(_ pct: Int?) -> some View {
        let good = (pct ?? 1) <= 0
        return Text(pct.map { "\($0 > 0 ? "+" : "")\($0)%" } ?? "新增")
            .font(.system(size: 10, weight: .semibold).monospacedDigit())
            .foregroundStyle(good ? LedgerTheme.green : LedgerTheme.coral)
            .frame(width: 44)
            .padding(.vertical, 2)
            .background(RoundedRectangle(cornerRadius: 5).fill(good ? LedgerTheme.greenSoft : LedgerTheme.coralSoft))
    }

    private func highlightRow(emoji: String, title: String, sub: String, value: String, mutedValue: Bool = false) -> some View {
        HStack(spacing: 10) {
            EmojiSquare(emoji: emoji)
            VStack(alignment: .leading, spacing: 2) {
                Text(title).font(.system(size: 13, weight: .semibold))
                Text(sub).font(.system(size: 10)).foregroundStyle(LedgerTheme.muted).lineLimit(1)
            }
            Spacer()
            Text(value)
                .font(.system(size: 13, weight: .semibold).monospacedDigit())
                .foregroundStyle(mutedValue ? LedgerTheme.muted : LedgerTheme.ink)
        }
        .foregroundStyle(LedgerTheme.ink)
        .padding(.horizontal, 12)
        .padding(.vertical, 9)
    }
}

// MARK: - Editor

struct TransactionEditorSheet: View {
    @Environment(\.dismiss) private var dismiss
    @State var transaction: Transaction
    let isNew: Bool
    let onSave: (Transaction) -> Void
    var onDelete: ((Transaction) -> Void)? = nil

    @State private var amountText: String = ""
    @State private var isFixed: Bool = false
    @State private var isSaving = false

    var body: some View {
        NavigationStack {
            Form {
                Picker("类型", selection: $transaction.type) {
                    ForEach(TransactionType.allCases) { t in Text(t.label).tag(t) }
                }
                .pickerStyle(.segmented)

                HStack {
                    Picker("币种", selection: $transaction.currency) {
                        ForEach(["CNY", "HKD", "USD", "JPY", "EUR", "GBP", "SGD"], id: \.self) { Text($0).tag($0) }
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

                if transaction.type == .expense {
                    Toggle("固定支出（房租 / 车贷等）", isOn: $isFixed)
                }

                TextField("描述", text: $transaction.description)
                TextField("日期 (YYYY-MM-DD)", text: $transaction.date)
                TextField("时间 (HH:mm)", text: $transaction.time)
                TextField("备注", text: $transaction.note)

                if transaction.currency != "CNY" {
                    Text("保存时将自动查询 \(transaction.date) 的 \(transaction.currency)→CNY 汇率")
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                }

                if !isNew, let onDelete {
                    Button("删除这笔", role: .destructive) {
                        onDelete(transaction)
                        dismiss()
                    }
                }
            }
            .navigationTitle(isNew ? "手动记一笔" : "编辑账单")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button("取消") { dismiss() }
                }
                ToolbarItem(placement: .confirmationAction) {
                    Button(isSaving ? "保存中" : "保存") {
                        Task { await save() }
                    }
                    .disabled(isSaving)
                }
            }
            .onAppear {
                amountText = transaction.amount > 0 ? String(transaction.amount) : ""
                isFixed = transaction.isFixed
            }
        }
    }

    private func save() async {
        isSaving = true
        let amt = Double(amountText) ?? transaction.amount
        let rate = await FXRates.fetchRate(for: transaction.currency, date: transaction.date)
        transaction.amount = amt
        transaction.fxToCNY = rate
        transaction.amountCNY = (amt * rate).rounded2()
        if transaction.type == .expense && isFixed != transaction.isFixed {
            transaction.setFixed(isFixed)
        }
        onSave(transaction)
        isSaving = false
        dismiss()
    }
}
