import PhotosUI
import SwiftUI

struct QuickAddView: View {
    @EnvironmentObject private var store: LedgerStore
    @StateObject private var speech = SpeechService()

    @State private var inputText = ""
    @State private var selectedPhoto: PhotosPickerItem?
    @State private var isParsing = false
    @State private var errorMessage: String?
    @State private var drafts: [Transaction] = []
    @State private var toastMessage: String?

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 16) {
                    // Status banner
                    if let toast = toastMessage {
                        HStack {
                            Image(systemName: "checkmark.circle.fill")
                                .foregroundStyle(.green)
                            Text(toast)
                                .font(.subheadline)
                            Spacer()
                        }
                        .padding(12)
                        .background(Color.green.opacity(0.12))
                        .clipShape(RoundedRectangle(cornerRadius: 12))
                    }

                    if let err = errorMessage ?? speech.errorMessage {
                        HStack(alignment: .top) {
                            Image(systemName: "exclamationmark.triangle.fill")
                                .foregroundStyle(.orange)
                            Text(err)
                                .font(.footnote)
                            Spacer()
                        }
                        .padding(12)
                        .background(Color.orange.opacity(0.12))
                        .clipShape(RoundedRectangle(cornerRadius: 12))
                    }

                    // Natural language input card
                    VStack(alignment: .leading, spacing: 10) {
                        Text("一句话记账")
                            .font(.headline)

                        TextEditor(text: $inputText)
                            .frame(minHeight: 88)
                            .padding(8)
                            .background(Color(.secondarySystemBackground))
                            .clipShape(RoundedRectangle(cornerRadius: 10))
                            .overlay(alignment: .topLeading) {
                                if inputText.isEmpty {
                                    Text("例如：午饭老乡鸡 55，打车 33.4；或者港币 120 买猫砂")
                                        .font(.subheadline)
                                        .foregroundStyle(.secondary)
                                        .padding(.horizontal, 13)
                                        .padding(.vertical, 16)
                                        .allowsHitTesting(false)
                                }
                            }

                        HStack(spacing: 12) {
                            // Voice button
                            Button {
                                errorMessage = nil
                                speech.toggleRecording { text in
                                    inputText = text
                                    Task { await parseInput(text, source: "voice") }
                                }
                            } label: {
                                Label(speech.isRecording ? "停止并识别" : "语音记账", systemImage: speech.isRecording ? "stop.circle.fill" : "mic.fill")
                                    .frame(maxWidth: .infinity)
                            }
                            .buttonStyle(.borderedProminent)
                            .tint(speech.isRecording ? .red : .blue)

                            // Screenshot OCR button
                            PhotosPicker(selection: $selectedPhoto, matching: .images) {
                                Label("截图识别", systemImage: "photo.on.rectangle")
                                    .frame(maxWidth: .infinity)
                            }
                            .buttonStyle(.bordered)
                        }

                        if speech.isRecording && !speech.transcript.isEmpty {
                            Text("正在听：\(speech.transcript)")
                                .font(.footnote)
                                .foregroundStyle(.secondary)
                        }

                        Button {
                            let text = inputText.trimmingCharacters(in: .whitespacesAndNewlines)
                            guard !text.isEmpty else { return }
                            Task { await parseInput(text, source: "text") }
                        } label: {
                            HStack {
                                if isParsing {
                                    ProgressView()
                                        .tint(.white)
                                }
                                Text(isParsing ? "AI 解析中..." : "AI 解析入账")
                                    .fontWeight(.semibold)
                            }
                            .frame(maxWidth: .infinity)
                            .padding(.vertical, 4)
                        }
                        .buttonStyle(.borderedProminent)
                        .disabled(isParsing || inputText.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
                    }
                    .padding()
                    .background(Color(.systemBackground))
                    .clipShape(RoundedRectangle(cornerRadius: 16))
                    .shadow(color: .black.opacity(0.05), radius: 8, y: 2)

                    // Parsed drafts confirmation
                    if !drafts.isEmpty {
                        VStack(alignment: .leading, spacing: 12) {
                            HStack {
                                Text("识别结果（\(drafts.count) 笔）")
                                    .font(.headline)
                                Spacer()
                                Button("清空") { drafts = [] }
                                    .font(.subheadline)
                                    .foregroundStyle(.secondary)
                            }

                            ForEach($drafts) { $draft in
                                DraftCard(draft: $draft) {
                                    drafts.removeAll { $0.id == draft.id }
                                }
                            }

                            Button {
                                store.add(drafts)
                                let count = drafts.count
                                drafts = []
                                inputText = ""
                                toastMessage = "已记下 \(count) 笔账单"
                            } label: {
                                Text("确认全部记下（\(drafts.count) 笔）")
                                    .fontWeight(.semibold)
                                    .frame(maxWidth: .infinity)
                                    .padding(.vertical, 6)
                            }
                            .buttonStyle(.borderedProminent)
                            .tint(.green)
                        }
                        .padding()
                        .background(Color(.systemBackground))
                        .clipShape(RoundedRectangle(cornerRadius: 16))
                        .shadow(color: .black.opacity(0.05), radius: 8, y: 2)
                    }

                    // Today's quick summary
                    let summary = store.monthlySummary(for: DateFormatters.currentYearMonth())
                    HStack {
                        VStack(alignment: .leading, spacing: 4) {
                            Text("本月支出 (\(DateFormatters.currentYearMonth()))")
                                .font(.caption)
                                .foregroundStyle(.secondary)
                            Text("¥\(summary.expenseCNY.moneyString)")
                                .font(.title2.bold())
                        }
                        Spacer()
                        VStack(alignment: .trailing, spacing: 4) {
                            Text("本月笔数")
                                .font(.caption)
                                .foregroundStyle(.secondary)
                            Text("\(summary.count) 笔")
                                .font(.headline)
                        }
                    }
                    .padding()
                    .background(Color(.secondarySystemBackground))
                    .clipShape(RoundedRectangle(cornerRadius: 14))
                }
                .padding()
            }
            .background(Color(.systemGroupedBackground))
            .navigationTitle("记账")
            .onChange(of: selectedPhoto) { newItem in
                guard let newItem else { return }
                Task { await handlePhoto(newItem) }
            }
        }
    }

    private func handlePhoto(_ item: PhotosPickerItem) async {
        errorMessage = nil
        toastMessage = nil
        isParsing = true
        defer {
            isParsing = false
            selectedPhoto = nil
        }

        do {
            guard let data = try await item.loadTransferable(type: Data.self),
                  let image = UIImage(data: data) else {
                errorMessage = "无法加载所选图片"
                return
            }
            let ocrText = try await OCRService.recognizeText(from: image)
            guard !ocrText.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
                errorMessage = "未从截图中识别到文字"
                return
            }
            inputText = ocrText
            let parsed = try await DeepSeekService.parseTransactions(
                input: ocrText,
                source: "screenshot",
                apiKey: store.apiKey,
                baseURL: store.apiBaseURL,
                model: store.apiModel
            )
            drafts = parsed
        } catch {
            errorMessage = error.localizedDescription
        }
    }

    private func parseInput(_ text: String, source: String) async {
        errorMessage = nil
        toastMessage = nil
        isParsing = true
        defer { isParsing = false }

        do {
            let parsed = try await DeepSeekService.parseTransactions(
                input: text,
                source: source,
                apiKey: store.apiKey,
                baseURL: store.apiBaseURL,
                model: store.apiModel
            )
            if parsed.isEmpty {
                errorMessage = "未识别出有效账单，请补充金额或描述"
            } else {
                drafts = parsed
            }
        } catch {
            errorMessage = error.localizedDescription
        }
    }
}

private struct DraftCard: View {
    @Binding var draft: Transaction
    let onRemove: () -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            HStack {
                Text("\(draft.subcategory)")
                    .font(.subheadline.bold())
                Text(draft.category)
                    .font(.caption)
                    .padding(.horizontal, 6)
                    .padding(.vertical, 2)
                    .background(Color.blue.opacity(0.12))
                    .clipShape(Capsule())
                Spacer()
                Text("\(draft.type == .expense ? "-" : "+")\(draft.currency) \(draft.amount.moneyString)")
                    .font(.headline)
                    .foregroundStyle(draft.type == .expense ? Color.primary : Color.green)
                Button(role: .destructive, action: onRemove) {
                    Image(systemName: "xmark.circle.fill")
                        .foregroundStyle(.secondary)
                }
                .buttonStyle(.plain)
            }

            HStack {
                TextField("描述", text: $draft.description)
                    .textFieldStyle(.roundedBorder)
                TextField("日期", text: $draft.date)
                    .textFieldStyle(.roundedBorder)
                    .frame(width: 112)
            }

            if draft.currency != "CNY" {
                Text("折合人民币：¥\(draft.amountCNY.moneyString)（汇率 \(draft.fxToCNY)）")
                    .font(.caption)
                    .foregroundStyle(.secondary)
            }
        }
        .padding(12)
        .background(Color(.secondarySystemBackground))
        .clipShape(RoundedRectangle(cornerRadius: 12))
    }
}
