import SwiftUI

struct ChatMessage: Identifiable {
    let id = UUID()
    let role: String
    let content: String
    let meta: String?
}

struct AskAIView: View {
    @EnvironmentObject private var store: LedgerStore

    @State private var messages: [ChatMessage] = []
    @State private var input = ""
    @State private var isLoading = false
    @FocusState private var inputFocused: Bool

    private let quickPrompts = [
        "扣掉房租车贷，本月比上月省了吗？",
        "今年给 Miki 花了多少？",
        "漂亮大类里哪个小类花最多？",
        "最近 30 天单笔最高的 5 笔",
    ]

    var body: some View {
        VStack(spacing: 0) {
            HStack {
                Text("问 AI")
                    .font(.system(size: 17, weight: .bold))
                    .foregroundStyle(LedgerTheme.ink)
                Spacer()
                if !messages.isEmpty {
                    Button("清空") { messages = [] }
                        .font(.system(size: 12, weight: .medium))
                        .foregroundStyle(LedgerTheme.muted)
                }
            }
            .padding(.horizontal, 16)
            .padding(.top, 8)
            .padding(.bottom, 6)

            ScrollViewReader { proxy in
                ScrollView(showsIndicators: false) {
                    VStack(alignment: .leading, spacing: 10) {
                        if messages.isEmpty {
                            FlowChips(items: quickPrompts) { p in
                                Task { await send(p) }
                            }
                            .padding(.top, 4)
                        }

                        ForEach(messages) { msg in
                            HStack {
                                if msg.role == "user" { Spacer(minLength: 48) }
                                VStack(alignment: .leading, spacing: 4) {
                                    Text(msg.content)
                                        .font(.system(size: 13.5))
                                        .textSelection(.enabled)
                                    if let meta = msg.meta {
                                        Text(meta).font(.system(size: 10)).foregroundStyle(LedgerTheme.muted)
                                    }
                                }
                                .foregroundStyle(msg.role == "user" ? Color.white : LedgerTheme.ink)
                                .padding(.horizontal, 13)
                                .padding(.vertical, 9)
                                .background {
                                    if msg.role == "user" {
                                        RoundedRectangle(cornerRadius: 18, style: .continuous).fill(LedgerTheme.ink)
                                    } else {
                                        Color.clear.frostedCard(cornerRadius: 18)
                                    }
                                }
                                if msg.role != "user" { Spacer(minLength: 48) }
                            }
                            .id(msg.id)
                        }

                        if isLoading {
                            HStack(spacing: 8) {
                                ProgressView().scaleEffect(0.8)
                                Text("正在查账…").font(.system(size: 12)).foregroundStyle(LedgerTheme.muted)
                            }
                            .id("loading")
                        }
                    }
                    .padding(.horizontal, 14)
                    .padding(.bottom, 20)
                }
                .onChange(of: messages.count) { _ in
                    if let last = messages.last {
                        withAnimation { proxy.scrollTo(last.id, anchor: .bottom) }
                    }
                }
            }

            // Bottom input bar
            HStack(spacing: 8) {
                TextField("问问你的账单…", text: $input, axis: .vertical)
                    .font(.system(size: 13.5))
                    .lineLimit(1...4)
                    .focused($inputFocused)
                    .submitLabel(.send)
                    .onSubmit { submit() }

                Button(action: submit) {
                    Image(systemName: "arrow.up")
                        .font(.system(size: 13, weight: .bold))
                        .foregroundStyle(.white)
                        .frame(width: 30, height: 30)
                        .background(Circle().fill(LedgerTheme.ink))
                }
                .buttonStyle(.plain)
                .disabled(isLoading || input.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
                .opacity(input.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty ? 0.4 : 1)
            }
            .padding(.leading, 16)
            .padding(.trailing, 6)
            .padding(.vertical, 6)
            .frostedCard(cornerRadius: 22)
            .padding(.horizontal, 14)
            .padding(.bottom, 70)
        }
    }

    private func submit() {
        let q = input.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !q.isEmpty, !isLoading else { return }
        input = ""
        Task { await send(q) }
    }

    private func send(_ question: String) async {
        let history = messages.map { ($0.role, $0.content) }
        messages.append(ChatMessage(role: "user", content: question, meta: nil))
        isLoading = true
        defer { isLoading = false }
        do {
            let res = try await DeepSeekService.askAI(
                question: question,
                history: history,
                transactions: store.transactions,
                apiKey: store.apiKey,
                baseURL: store.apiBaseURL,
                model: store.apiModel
            )
            messages.append(ChatMessage(role: "assistant", content: res.answer, meta: res.toolCallsCount > 0 ? "查账 \(res.toolCallsCount) 次" : nil))
        } catch {
            messages.append(ChatMessage(role: "assistant", content: "出错了：\(error.localizedDescription)", meta: nil))
        }
    }
}

private struct FlowChips: View {
    let items: [String]
    let onTap: (String) -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            ForEach(items, id: \.self) { item in
                Button { onTap(item) } label: {
                    Text(item)
                        .font(.system(size: 12, weight: .medium))
                        .foregroundStyle(LedgerTheme.ink)
                        .padding(.horizontal, 12)
                        .padding(.vertical, 7)
                        .frostedCard(cornerRadius: 99, strong: false)
                }
                .buttonStyle(.plain)
            }
        }
    }
}
