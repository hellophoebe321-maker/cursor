import SwiftUI

struct ChatMessage: Identifiable {
    let id = UUID()
    let role: String // "user" or "assistant"
    let content: String
    let meta: String?
}

struct AskAIView: View {
    @EnvironmentObject private var store: LedgerStore

    @State private var messages: [ChatMessage] = []
    @State private var input = ""
    @State private var isLoading = false

    private let quickPrompts = [
        "本月花了多少钱？按分类排一下",
        "上个月餐饮和交通分别花了多少？",
        "今年给 Miki 一共花了多少钱？",
        "最近 30 天单笔消费最高的前 5 笔是什么？",
    ]

    var body: some View {
        NavigationStack {
            VStack(spacing: 0) {
                ScrollViewReader { proxy in
                    ScrollView {
                        VStack(alignment: .leading, spacing: 12) {
                            if messages.isEmpty {
                                VStack(alignment: .leading, spacing: 10) {
                                    Text("你可以这样问我：")
                                        .font(.subheadline.bold())
                                        .foregroundStyle(.secondary)
                                    ForEach(quickPrompts, id: \.self) { prompt in
                                        Button {
                                            Task { await send(prompt) }
                                        } label: {
                                            Text(prompt)
                                                .font(.subheadline)
                                                .frame(maxWidth: .infinity, alignment: .leading)
                                                .padding(12)
                                                .background(Color(.secondarySystemBackground))
                                                .clipShape(RoundedRectangle(cornerRadius: 12))
                                        }
                                        .buttonStyle(.plain)
                                    }
                                }
                                .padding(.top, 12)
                            }

                            ForEach(messages) { msg in
                                HStack {
                                    if msg.role == "user" { Spacer(minLength: 40) }
                                    VStack(alignment: .leading, spacing: 4) {
                                        Text(msg.content)
                                            .font(.body)
                                            .textSelection(.enabled)
                                        if let meta = msg.meta {
                                            Text(meta)
                                                .font(.caption2)
                                                .foregroundStyle(.secondary)
                                        }
                                    }
                                    .padding(12)
                                    .background(msg.role == "user" ? Color.blue.opacity(0.15) : Color(.secondarySystemBackground))
                                    .clipShape(RoundedRectangle(cornerRadius: 14))
                                    if msg.role != "user" { Spacer(minLength: 40) }
                                }
                                .id(msg.id)
                            }

                            if isLoading {
                                HStack(spacing: 8) {
                                    ProgressView()
                                    Text("正在查账分析...")
                                        .font(.footnote)
                                        .foregroundStyle(.secondary)
                                }
                                .padding(.vertical, 6)
                            }
                        }
                        .padding()
                    }
                    .onChange(of: messages.count) { _ in
                        if let last = messages.last {
                            withAnimation {
                                proxy.scrollTo(last.id, anchor: .bottom)
                            }
                        }
                    }
                }

                Divider()

                HStack(spacing: 8) {
                    TextField("问问你的账单...", text: $input, axis: .vertical)
                        .lineLimit(1...4)
                        .padding(10)
                        .background(Color(.secondarySystemBackground))
                        .clipShape(RoundedRectangle(cornerRadius: 12))

                    Button {
                        let q = input.trimmingCharacters(in: .whitespacesAndNewlines)
                        guard !q.isEmpty else { return }
                        input = ""
                        Task { await send(q) }
                    } label: {
                        Image(systemName: "arrow.up.circle.fill")
                            .font(.title2)
                    }
                    .disabled(isLoading || input.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
                }
                .padding(10)
                .background(Color(.systemBackground))
            }
            .navigationTitle("问 AI")
            .toolbar {
                if !messages.isEmpty {
                    ToolbarItem(placement: .topBarTrailing) {
                        Button("清空") { messages = [] }
                    }
                }
            }
        }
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
            let meta = res.toolCallsCount > 0 ? "调用查账工具 \(res.toolCallsCount) 次" : nil
            messages.append(ChatMessage(role: "assistant", content: res.answer, meta: meta))
        } catch {
            messages.append(ChatMessage(role: "assistant", content: "出错了：\(error.localizedDescription)", meta: nil))
        }
    }
}
