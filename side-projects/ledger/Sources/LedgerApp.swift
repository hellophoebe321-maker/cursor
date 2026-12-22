import SwiftUI

enum LedgerTab: String, CaseIterable, Identifiable {
    case add = "记账"
    case stats = "统计"
    case ai = "问 AI"
    case settings = "设置"

    var id: String { rawValue }
}

enum LedgerTheme {
    static let canvas = Color(red: 0.980, green: 0.973, blue: 0.961)      // #FAF8F5 Warm White
    static let ink = Color(red: 0.086, green: 0.086, blue: 0.082)         // #161615 Ink Black
    static let muted = Color(red: 0.471, green: 0.459, blue: 0.435)       // #78756F
    static let subtleFill = Color.black.opacity(0.045)
    static let hairline = Color.black.opacity(0.07)
    static let glassBorder = Color.white.opacity(0.84)

    static let coral = Color(red: 0.851, green: 0.325, blue: 0.220)       // #D95338
    static let coralSoft = Color(red: 0.851, green: 0.325, blue: 0.220).opacity(0.12)
    static let green = Color(red: 0.114, green: 0.478, blue: 0.298)       // #1D7A4C
    static let greenSoft = Color(red: 0.114, green: 0.478, blue: 0.298).opacity(0.12)
    static let amber = Color(red: 0.706, green: 0.412, blue: 0.118)       // #B4691E
    static let amberSoft = Color(red: 0.706, green: 0.412, blue: 0.118).opacity(0.13)
}

struct MeshAuraBackground: View {
    var intensity: Double = 1.0
    @State private var animate = false

    var body: some View {
        ZStack {
            LedgerTheme.canvas.ignoresSafeArea()

            GeometryReader { geo in
                let w = geo.size.width
                let h = geo.size.height

                ZStack {
                    Circle()
                        .fill(Color(red: 1.00, green: 0.678, blue: 0.529)) // Warm peach #FFAD87
                        .frame(width: 260, height: 260)
                        .blur(radius: 58)
                        .opacity(0.72 * intensity)
                        .offset(x: animate ? -w * 0.20 : -w * 0.28, y: animate ? -h * 0.10 : -h * 0.04)

                    Circle()
                        .fill(Color(red: 0.988, green: 0.835, blue: 0.506)) // Apricot gold #FCD581
                        .frame(width: 250, height: 250)
                        .blur(radius: 60)
                        .opacity(0.68 * intensity)
                        .offset(x: animate ? w * 0.28 : w * 0.20, y: animate ? -h * 0.16 : -h * 0.22)

                    Circle()
                        .fill(Color(red: 0.639, green: 0.875, blue: 0.827)) // Mint sage #A3DFD3
                        .frame(width: 240, height: 240)
                        .blur(radius: 62)
                        .opacity(0.58 * intensity)
                        .offset(x: animate ? -w * 0.22 : -w * 0.14, y: animate ? h * 0.20 : h * 0.26)

                    Circle()
                        .fill(Color(red: 0.847, green: 0.745, blue: 0.953)) // Soft lavender #D8BEF3
                        .frame(width: 225, height: 225)
                        .blur(radius: 60)
                        .opacity(0.62 * intensity)
                        .offset(x: animate ? w * 0.22 : w * 0.28, y: animate ? h * 0.30 : h * 0.24)
                }
                .frame(maxWidth: .infinity, maxHeight: .infinity)
            }
            .ignoresSafeArea()
        }
        .onAppear {
            withAnimation(.easeInOut(duration: 9.0).repeatForever(autoreverses: true)) {
                animate = true
            }
        }
    }
}

struct FrostedCardModifier: ViewModifier {
    var cornerRadius: CGFloat = 20
    var strong: Bool = true

    func body(content: Content) -> some View {
        content
            .background(
                RoundedRectangle(cornerRadius: cornerRadius, style: .continuous)
                    .fill(strong ? Color.white.opacity(0.76) : Color.white.opacity(0.60))
                    .background(
                        .ultraThinMaterial,
                        in: RoundedRectangle(cornerRadius: cornerRadius, style: .continuous)
                    )
            )
            .overlay(
                RoundedRectangle(cornerRadius: cornerRadius, style: .continuous)
                    .stroke(LedgerTheme.glassBorder, lineWidth: 1)
            )
            .shadow(color: Color.black.opacity(0.05), radius: 14, x: 0, y: 6)
    }
}

extension View {
    func frostedCard(cornerRadius: CGFloat = 20, strong: Bool = true) -> some View {
        modifier(FrostedCardModifier(cornerRadius: cornerRadius, strong: strong))
    }
}

@main
struct LedgerApp: App {
    @StateObject private var store = LedgerStore()
    @State private var selectedTab: LedgerTab = .add

    var body: some Scene {
        WindowGroup {
            ZStack(alignment: .bottom) {
                MeshAuraBackground(intensity: selectedTab == .add ? 1.0 : 0.55)

                Group {
                    switch selectedTab {
                    case .add:
                        QuickAddView()
                    case .stats:
                        TransactionsView()
                    case .ai:
                        AskAIView()
                    case .settings:
                        SettingsView()
                    }
                }
                .frame(maxWidth: .infinity, maxHeight: .infinity)

                // Floating Frosted Glass Capsule Tab Bar
                HStack(spacing: 4) {
                    ForEach(LedgerTab.allCases) { tab in
                        let active = (selectedTab == tab)
                        Button {
                            withAnimation(.spring(response: 0.28, dampingFraction: 0.84)) {
                                selectedTab = tab
                            }
                        } label: {
                            Text(tab.rawValue)
                                .font(.system(size: 12, weight: active ? .semibold : .medium))
                                .foregroundStyle(active ? Color.white : LedgerTheme.muted)
                                .frame(maxWidth: .infinity)
                                .padding(.vertical, 9)
                                .background(
                                    Capsule()
                                        .fill(active ? LedgerTheme.ink : Color.clear)
                                )
                        }
                        .buttonStyle(.plain)
                    }
                }
                .padding(4)
                .background(
                    Capsule()
                        .fill(Color.white.opacity(0.78))
                        .background(.ultraThinMaterial, in: Capsule())
                )
                .overlay(
                    Capsule()
                        .stroke(LedgerTheme.glassBorder, lineWidth: 1)
                )
                .shadow(color: Color.black.opacity(0.08), radius: 16, x: 0, y: 6)
                .padding(.horizontal, 18)
                .padding(.bottom, 8)
            }
            .environmentObject(store)
            .preferredColorScheme(.light)
        }
    }
}
