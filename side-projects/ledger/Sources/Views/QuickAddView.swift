import PhotosUI
import SwiftUI

struct QuickAddView: View {
    @EnvironmentObject private var store: LedgerStore
    @StateObject private var speech = SpeechService()

    @State private var showingTextSheet = false
    @State private var quickText = ""
    @State private var selectedPhoto: PhotosPickerItem?
    @State private var isParsing = false
    @State private var errorMessage: String?
    @State private var drafts: [Transaction] = []
    @State private var showingDraftSheet = false
    @State private var toastMessage: String?

    var body: some View {
        ZStack {
            // Variant 4 Centerpiece: Greeting + 46pt Frosted Glass Trigger Capsule
            VStack(spacing: 24) {
                Text(DateFormatters.greeting())
                    .font(.system(size: 28, weight: .semibold))
                    .tracking(-0.5)
                    .foregroundStyle(LedgerTheme.ink)

                HStack(spacing: 8) {
                    Button {
                        errorMessage = nil
                        showingTextSheet = true
                    } label: {
                        Text(isParsing ? "正在识别账单…" : "输入一句话记账…")
                            .font(.system(size: 13.5, weight: .medium))
                            .foregroundStyle(LedgerTheme.muted)
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .contentShape(Rectangle())
                    }
                    .buttonStyle(.plain)
                    .disabled(isParsing)

                    PhotosPicker(selection: $selectedPhoto, matching: .images) {
                        ZStack {
                            Circle()
                                .fill(LedgerTheme.subtleFill)
                                .frame(width: 34, height: 34)
                            Image(systemName: "photo.on.rectangle")
                                .font(.system(size: 14, weight: .medium))
                                .foregroundStyle(LedgerTheme.ink)
                        }
                    }
                    .disabled(isParsing)
                }
                .padding(.leading, 18)
                .padding(.trailing, 6)
                .frame(height: 46)
                .background(
                    Capsule()
                        .fill(Color.white.opacity(0.76))
                        .background(.ultraThinMaterial, in: Capsule())
                )
                .overlay(
                    Capsule()
                        .stroke(LedgerTheme.glassBorder, lineWidth: 1)
                )
                .shadow(color: Color.black.opacity(0.06), radius: 16, x: 0, y: 6)
                .padding(.horizontal, 26)
            }
            .offset(y: -36)

            // Top Transient Toast / Error Capsule
            VStack {
                if let toast = toastMessage {
                    Text(toast)
                        .font(.system(size: 12.5, weight: .semibold))
                        .foregroundStyle(.white)
                        .padding(.horizontal, 16)
                        .padding(.vertical, 8)
                        .background(Capsule().fill(LedgerTheme.ink))
                        .shadow(color: Color.black.opacity(0.14), radius: 10, y: 4)
                        .transition(.move(edge: .top).combined(with: .opacity))
                } else if let err = errorMessage ?? speech.errorMessage {
                    HStack(spacing: 6) {
                        Image(systemName: "exclamationmark.circle.fill")
                            .font(.system(size: 13))
                        Text(err)
                            .font(.system(size: 12, weight: .medium))
                            .lineLimit(2)
                        Button {
                            errorMessage = nil
                            speech.errorMessage = nil
                        } label: {
                            Image(systemName: "xmark")
                                .font(.system(size: 10, weight: .bold))
                        }
                    }
                    .foregroundStyle(LedgerTheme.coral)
                    .padding(.horizontal, 14)
                    .padding(.vertical, 8)
                    .frostedCard(cornerRadius: 99)
                    .padding(.horizontal, 20)
                    .transition(.move(edge: .top).combined(with: .opacity))
                }
                Spacer()
            }
            .padding(.top, 12)
            .animation(.spring(response: 0.3, dampingFraction: 0.82), value: toastMessage)
            .animation(.spring(response: 0.3, dampingFraction: 0.82), value: errorMessage)

            // Bottom Centered Floating Voice FAB (Ink Black -> Coral Recording Pill)
            VStack {
                Spacer()
                Button {
                    errorMessage = nil
                    speech.toggleRecording { finalTranscript in
                        Task { await parseInput(finalTranscript, source: "voice") }
                    }
                } label: {
                    HStack(spacing: 8) {
                        if isParsing {
                            ProgressView()
                                .tint(.white)
                                .scaleEffect(0.85)
                            Text("识别中…")
                                .font(.system(size: 12.5, weight: .semibold))
                        } else if speech.isRecording {
                            RecordingWaveView()
                            Text(speech.transcript.isEmpty ? "正在听，轻点完成…" : speech.transcript)
                                .font(.system(size: 12.5, weight: .semibold))
                                .lineLimit(1)
                                .truncationMode(.head)
                                .frame(maxWidth: 200)
                        } else {
                            Image(systemName: "mic.fill")
                                .font(.system(size: 20, weight: .semibold))
                        }
                    }
                    .foregroundStyle(.white)
                    .padding(.horizontal, (speech.isRecording || isParsing) ? 18 : 0)
                    .frame(minWidth: 58, minHeight: 58)
                    .background(
                        Capsule()
                            .fill(speech.isRecording ? LedgerTheme.coral : LedgerTheme.ink)
                    )
                    .shadow(
                        color: (speech.isRecording ? LedgerTheme.coral : LedgerTheme.ink).opacity(0.26),
                        radius: 14,
                        x: 0,
                        y: 7
                    )
                }
                .buttonStyle(.plain)
                .disabled(isParsing)
                .animation(.spring(response: 0.28, dampingFraction: 0.82), value: speech.isRecording)
                .animation(.spring(response: 0.28, dampingFraction: 0.82), value: isParsing)
                .padding(.bottom, 74)
            }
        }
        .onChange(of: selectedPhoto) { newItem in
            guard let newItem else { return }
            Task { await handlePhoto(newItem) }
        }
        .sheet(isPresented: $showingTextSheet) {
            QuickTextInputSheet(text: $quickText) { submitted in
                showingTextSheet = false
                Task { await parseInput(submitted, source: "text") }
            }
            .presentationDetents([.height(130)])
            .presentationDragIndicator(.visible)
        }
        .sheet(isPresented: $showingDraftSheet) {
            ConfirmDraftsSheet(
                drafts: $drafts,
                onCancel: {
                    drafts = []
                    showingDraftSheet = false
                },
                onConfirm: { confirmed in
                    store.add(confirmed)
                    let count = confirmed.count
                    drafts = []
                    quickText = ""
                    showingDraftSheet = false
                    showToast("已记下 \(count) 笔")
                }
            )
            .presentationDetents([.medium, .large])
            .presentationDragIndicator(.visible)
        }
    }

    private func showToast(_ msg: String) {
        toastMessage = msg
        Task {
            try? await Task.sleep(nanoseconds: 1_800_000_000)
            if toastMessage == msg {
                toastMessage = nil
            }
        }
    }

    private func handlePhoto(_ item: PhotosPickerItem) async {
        errorMessage = nil
        isParsing = true
        defer {
            isParsing = false
            selectedPhoto = nil
        }

        do {
            guard let data = try await item.loadTransferable(type: Data.self),
                  let image = UIImage(data: data) else {
                errorMessage = "无法读取所选图片"
                return
            }
            let ocrText = try await OCRService.recognizeText(from: image)
            guard !ocrText.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else {
                errorMessage = "未从截图中识别出文字"
                return
            }
            let parsed = try await DeepSeekService.parseTransactions(
                input: ocrText,
                source: "screenshot",
                apiKey: store.apiKey,
                baseURL: store.apiBaseURL,
                model: store.apiModel
            )
            if parsed.isEmpty {
                errorMessage = "未能从截图中识别出账单金额"
            } else {
                drafts = parsed
                showingDraftSheet = true
            }
        } catch {
            errorMessage = error.localizedDescription
        }
    }

    private func parseInput(_ text: String, source: String) async {
        let trimmed = text.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !trimmed.isEmpty else { return }
        errorMessage = nil
        isParsing = true
        defer { isParsing = false }

        do {
            let parsed = try await DeepSeekService.parseTransactions(
                input: trimmed,
                source: source,
                apiKey: store.apiKey,
                baseURL: store.apiBaseURL,
                model: store.apiModel
            )
            if parsed.isEmpty {
                errorMessage = "未识别出有效账单，请补充金额与描述"
            } else {
                drafts = parsed
                showingDraftSheet = true
            }
        } catch {
            errorMessage = error.localizedDescription
        }
    }
}

// MARK: - Animated Waveform Bars

private struct RecordingWaveView: View {
    @State private var active = false

    var body: some View {
        HStack(spacing: 2.5) {
            ForEach(0..<4, id: \.self) { idx in
                Capsule()
                    .fill(Color.white)
                    .frame(width: 2.5, height: active ? 15 : 5)
                    .animation(
                        .easeInOut(duration: 0.42)
                            .repeatForever(autoreverses: true)
                            .delay(Double(idx) * 0.1),
                        value: active
                    )
            }
        }
        .onAppear { active = true }
    }
}

// MARK: - Transient Slim Text Input Sheet

private struct QuickTextInputSheet: View {
    @Binding var text: String
    let onSubmit: (String) -> Void
    @FocusState private var focused: Bool

    var body: some View {
        VStack(spacing: 12) {
            HStack(spacing: 8) {
                TextField("如：午饭老乡鸡 55，港币 120 买猫砂…", text: $text)
                    .font(.system(size: 14))
                    .focused($focused)
                    .submitLabel(.send)
                    .onSubmit {
                        let t = text.trimmingCharacters(in: .whitespacesAndNewlines)
                        if !t.isEmpty { onSubmit(t) }
                    }

                Button {
                    let t = text.trimmingCharacters(in: .whitespacesAndNewlines)
                    if !t.isEmpty { onSubmit(t) }
                } label: {
                    Text("识别")
                        .font(.system(size: 12.5, weight: .semibold))
                        .foregroundStyle(.white)
                        .padding(.horizontal, 14)
                        .frame(height: 30)
                        .background(Capsule().fill(LedgerTheme.ink))
                }
                .disabled(text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
            }
            .padding(.leading, 16)
            .padding(.trailing, 7)
            .frame(height: 44)
            .background(
                Capsule()
                    .fill(Color.white)
                    .overlay(Capsule().stroke(LedgerTheme.hairline, lineWidth: 1))
            )
            .padding(.horizontal, 16)
        }
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .background(LedgerTheme.canvas.ignoresSafeArea())
        .onAppear {
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.1) {
                focused = true
            }
        }
    }
}

// MARK: - Transient Confirmation Bottom Sheet

private struct ConfirmDraftsSheet: View {
    @Binding var drafts: [Transaction]
    let onCancel: () -> Void
    let onConfirm: ([Transaction]) -> Void

    @State private var editingDraft: Transaction?

    private var totalCNY: Double {
        drafts.reduce(0.0) { acc, tx in
            acc + (tx.type == .expense ? tx.amountCNY : tx.amountCNY)
        }.rounded2()
    }

    var body: some View {
        VStack(spacing: 14) {
            HStack {
                Text("确认入账 · \(drafts.count) 笔")
                    .font(.system(size: 15, weight: .bold))
                    .foregroundStyle(LedgerTheme.ink)
                Spacer()
                Button("取消", action: onCancel)
                    .font(.system(size: 13, weight: .medium))
                    .foregroundStyle(LedgerTheme.muted)
            }
            .padding(.horizontal, 18)
            .padding(.top, 14)

            ScrollView {
                VStack(spacing: 0) {
                    ForEach(Array(drafts.enumerated()), id: \.element.id) { index, tx in
                        HStack(spacing: 10) {
                            Text(tx.emoji)
                                .font(.system(size: 15))
                                .frame(width: 32, height: 32)
                                .background(
                                    RoundedRectangle(cornerRadius: 9, style: .continuous)
                                        .fill(LedgerTheme.subtleFill)
                                )

                            VStack(alignment: .leading, spacing: 2) {
                                HStack(spacing: 6) {
                                    Text(tx.description.isEmpty ? tx.shortSubcategoryName : tx.description)
                                        .font(.system(size: 13.5, weight: .semibold))
                                        .foregroundStyle(LedgerTheme.ink)
                                        .lineLimit(1)

                                    if tx.type == .expense {
                                        Button {
                                            drafts[index].setFixed(!tx.isFixed)
                                        } label: {
                                            Text(tx.isFixed ? "固定" : "日常")
                                                .font(.system(size: 10, weight: .semibold))
                                                .foregroundStyle(tx.isFixed ? LedgerTheme.amber : LedgerTheme.muted)
                                                .padding(.horizontal, 6)
                                                .padding(.vertical, 2)
                                                .background(
                                                    RoundedRectangle(cornerRadius: 5, style: .continuous)
                                                        .fill(tx.isFixed ? LedgerTheme.amberSoft : LedgerTheme.subtleFill)
                                                )
                                        }
                                        .buttonStyle(.plain)
                                    }
                                }

                                HStack(spacing: 4) {
                                    Text("\(tx.category) · \(tx.shortSubcategoryName) · \(tx.date)")
                                    if tx.currency != "CNY" {
                                        Text("· 汇率 \(String(format: "%.4f", tx.fxToCNY))")
                                    }
                                }
                                .font(.system(size: 10.5))
                                .foregroundStyle(LedgerTheme.muted)
                            }
                            .contentShape(Rectangle())
                            .onTapGesture {
                                editingDraft = tx
                            }

                            Spacer()

                            VStack(alignment: .trailing, spacing: 1) {
                                Text("\(tx.type == .expense ? "-" : "+")¥\(tx.amountCNY.moneyString)")
                                    .font(.system(size: 13.5, weight: .semibold).monospacedDigit())
                                    .foregroundStyle(tx.type == .expense ? LedgerTheme.ink : LedgerTheme.green)
                                if tx.currency != "CNY" {
                                    Text("\(tx.currency) \(tx.amount.moneyString)")
                                        .font(.system(size: 10.5).monospacedDigit())
                                        .foregroundStyle(LedgerTheme.muted)
                                }
                            }
                            .onTapGesture {
                                editingDraft = tx
                            }

                            if drafts.count > 1 {
                                Button {
                                    drafts.removeAll { $0.id == tx.id }
                                } label: {
                                    Image(systemName: "xmark.circle.fill")
                                        .font(.system(size: 15))
                                        .foregroundStyle(LedgerTheme.muted.opacity(0.45))
                                }
                                .buttonStyle(.plain)
                            }
                        }
                        .padding(.horizontal, 13)
                        .padding(.vertical, 10)

                        if index < drafts.count - 1 {
                            Divider().overlay(LedgerTheme.hairline)
                        }
                    }
                }
                .background(
                    RoundedRectangle(cornerRadius: 18, style: .continuous)
                        .fill(Color.white.opacity(0.88))
                        .overlay(
                            RoundedRectangle(cornerRadius: 18, style: .continuous)
                                .stroke(LedgerTheme.hairline, lineWidth: 1)
                        )
                )
                .padding(.horizontal, 16)
            }

            Button {
                onConfirm(drafts)
            } label: {
                Text("确认记下 · ¥\(totalCNY.moneyString)")
                    .font(.system(size: 13.5, weight: .semibold).monospacedDigit())
                    .foregroundStyle(.white)
                    .frame(maxWidth: .infinity)
                    .padding(.vertical, 13)
                    .background(Capsule().fill(LedgerTheme.ink))
            }
            .buttonStyle(.plain)
            .padding(.horizontal, 16)
            .padding(.bottom, 12)
        }
        .background(LedgerTheme.canvas.ignoresSafeArea())
        .sheet(item: $editingDraft) { item in
            TransactionEditorSheet(transaction: item, isNew: false) { updated in
                if let idx = drafts.firstIndex(where: { $0.id == updated.id }) {
                    drafts[idx] = updated
                }
            }
        }
    }
}
