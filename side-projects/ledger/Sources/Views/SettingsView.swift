import SwiftUI
import UniformTypeIdentifiers

struct SettingsView: View {
    @EnvironmentObject private var store: LedgerStore

    @State private var showingFolderPicker = false
    @State private var showingCSVImporter = false
    @State private var exportURL: URL?
    @State private var hkdRateText: String = String(FXRates.defaultRate(for: "HKD"))

    var body: some View {
        NavigationStack {
            Form {
                Section(header: Text("iCloud Drive 账本文件夹"), footer: Text("选择 iCloud Drive 中的文件夹后，账单会实时同步为该文件夹下的 ledger.csv，换机或重装不丢数据。")) {
                    HStack {
                        Text("当前文件夹")
                        Spacer()
                        Text(store.folderName)
                            .foregroundStyle(.secondary)
                    }
                    Button("选择 iCloud Drive 文件夹") {
                        showingFolderPicker = true
                    }
                    Button("重新从文件夹读取") {
                        store.load()
                    }
                }

                Section(header: Text("历史账单 CSV")) {
                    Button("一次性导入历史 CSV") {
                        showingCSVImporter = true
                    }
                    if let url = exportURL {
                        ShareLink("分享导出的 CSV", item: url)
                    }
                    Button("导出当前账本为 CSV") {
                        exportURL = store.exportCSVToTemp()
                    }
                    HStack {
                        Text("当前总笔数")
                        Spacer()
                        Text("\(store.transactions.count) 笔")
                            .foregroundStyle(.secondary)
                    }
                }

                Section(header: Text("DeepSeek API")) {
                    SecureField("API Key (sk-...)", text: $store.apiKey)
                        .textInputAutocapitalization(.never)
                        .autocorrectionDisabled()
                    TextField("Base URL", text: $store.apiBaseURL)
                        .textInputAutocapitalization(.never)
                        .autocorrectionDisabled()
                    TextField("Model", text: $store.apiModel)
                        .textInputAutocapitalization(.never)
                        .autocorrectionDisabled()
                }

                Section(header: Text("默认汇率（对 CNY）")) {
                    HStack {
                        Text("1 HKD =")
                        TextField("0.92", text: $hkdRateText)
                            .keyboardType(.decimalPad)
                            .multilineTextAlignment(.trailing)
                            .onChange(of: hkdRateText) { val in
                                if let rate = Double(val), rate > 0 {
                                    FXRates.saveRate(rate, for: "HKD")
                                }
                            }
                        Text("CNY")
                    }
                }

                if !store.statusMessage.isEmpty {
                    Section(header: Text("状态")) {
                        Text(store.statusMessage)
                            .font(.footnote)
                            .foregroundStyle(.secondary)
                    }
                }
            }
            .navigationTitle("设置")
            .fileImporter(
                isPresented: $showingFolderPicker,
                allowedContentTypes: [.folder],
                allowsMultipleSelection: false
            ) { result in
                if case .success(let urls) = result, let url = urls.first {
                    store.setFolder(url: url)
                }
            }
            .fileImporter(
                isPresented: $showingCSVImporter,
                allowedContentTypes: [.commaSeparatedText, .plainText],
                allowsMultipleSelection: false
            ) { result in
                if case .success(let urls) = result, let url = urls.first {
                    _ = store.importCSV(from: url)
                }
            }
        }
    }
}
