import SwiftUI
import UniformTypeIdentifiers

struct SettingsView: View {
    @EnvironmentObject private var store: LedgerStore

    @State private var showingFolderPicker = false
    @State private var showingCSVImporter = false
    @State private var exportURL: URL?

    var body: some View {
        ScrollView(showsIndicators: false) {
            VStack(alignment: .leading, spacing: 12) {
                Text("设置")
                    .font(.system(size: 17, weight: .bold))
                    .foregroundStyle(LedgerTheme.ink)
                    .padding(.horizontal, 2)

                // iCloud
                VStack(spacing: 10) {
                    HStack(spacing: 10) {
                        EmojiSquare(emoji: "☁️")
                        VStack(alignment: .leading, spacing: 2) {
                            Text("iCloud Drive 同步").font(.system(size: 13, weight: .semibold))
                            Text(store.isICloudBound ? "\(store.folderName) / ledger.csv" : "选择 iCloud Drive 里的文件夹")
                                .font(.system(size: 11))
                                .foregroundStyle(LedgerTheme.muted)
                        }
                        Spacer()
                        Text(store.isICloudBound ? "已同步" : "未绑定")
                            .font(.system(size: 10, weight: .semibold))
                            .foregroundStyle(store.isICloudBound ? LedgerTheme.green : LedgerTheme.muted)
                            .padding(.horizontal, 8)
                            .padding(.vertical, 3)
                            .background(Capsule().fill(store.isICloudBound ? LedgerTheme.greenSoft : LedgerTheme.subtleFill))
                    }
                    .foregroundStyle(LedgerTheme.ink)

                    HStack(spacing: 8) {
                        pillButton(store.isICloudBound ? "切换文件夹" : "选择文件夹") { showingFolderPicker = true }
                        pillButton("重新读取") { store.load() }
                    }
                }
                .padding(14)
                .frostedCard(cornerRadius: 20)

                // Data
                VStack(spacing: 0) {
                    row("账单总数", value: "\(store.transactions.count) 笔")
                    Divider().overlay(LedgerTheme.hairline)
                    Button { showingCSVImporter = true } label: { row("导入历史 CSV", value: "›") }
                        .buttonStyle(.plain)
                    Divider().overlay(LedgerTheme.hairline)
                    Button { exportURL = store.exportCSVToTemp() } label: { row("导出当前账本", value: "›") }
                        .buttonStyle(.plain)
                    if let url = exportURL {
                        Divider().overlay(LedgerTheme.hairline)
                        ShareLink(item: url) { row("分享导出的 CSV", value: "↗") }
                    }
                }
                .frostedCard(cornerRadius: 20)

                // AI
                VStack(spacing: 0) {
                    field("DeepSeek Key") {
                        SecureField("sk-...", text: $store.apiKey)
                    }
                    Divider().overlay(LedgerTheme.hairline)
                    field("Base URL") {
                        TextField("https://api.deepseek.com", text: $store.apiBaseURL)
                    }
                    Divider().overlay(LedgerTheme.hairline)
                    field("模型") {
                        TextField("deepseek-chat", text: $store.apiModel)
                    }
                    Divider().overlay(LedgerTheme.hairline)
                    row("外币汇率", value: "自动按账单当日汇率", valueColor: LedgerTheme.green)
                }
                .frostedCard(cornerRadius: 20)

                if !store.statusMessage.isEmpty {
                    Text(store.statusMessage)
                        .font(.system(size: 11))
                        .foregroundStyle(LedgerTheme.muted)
                        .padding(.horizontal, 4)
                }
            }
            .padding(.horizontal, 14)
            .padding(.top, 8)
            .padding(.bottom, 96)
        }
        .fileImporter(isPresented: $showingFolderPicker, allowedContentTypes: [.folder], allowsMultipleSelection: false) { result in
            if case .success(let urls) = result, let url = urls.first { store.setFolder(url: url) }
        }
        .fileImporter(isPresented: $showingCSVImporter, allowedContentTypes: [.commaSeparatedText, .plainText], allowsMultipleSelection: false) { result in
            if case .success(let urls) = result, let url = urls.first { _ = store.importCSV(from: url) }
        }
    }

    private func pillButton(_ title: String, action: @escaping () -> Void) -> some View {
        Button(action: action) {
            Text(title)
                .font(.system(size: 12, weight: .semibold))
                .foregroundStyle(LedgerTheme.ink)
                .frame(maxWidth: .infinity)
                .padding(.vertical, 8)
                .background(RoundedRectangle(cornerRadius: 12).fill(LedgerTheme.subtleFill))
        }
        .buttonStyle(.plain)
    }

    private func row(_ title: String, value: String, valueColor: Color = LedgerTheme.muted) -> some View {
        HStack {
            Text(title).font(.system(size: 13)).foregroundStyle(LedgerTheme.ink)
            Spacer()
            Text(value).font(.system(size: 12).monospacedDigit()).foregroundStyle(valueColor)
        }
        .padding(.horizontal, 14)
        .padding(.vertical, 11)
        .contentShape(Rectangle())
    }

    private func field<Content: View>(_ title: String, @ViewBuilder content: () -> Content) -> some View {
        HStack {
            Text(title).font(.system(size: 13)).foregroundStyle(LedgerTheme.ink)
            Spacer(minLength: 16)
            content()
                .font(.system(size: 12))
                .multilineTextAlignment(.trailing)
                .textInputAutocapitalization(.never)
                .autocorrectionDisabled()
                .foregroundStyle(LedgerTheme.muted)
        }
        .padding(.horizontal, 14)
        .padding(.vertical, 11)
    }
}
