import SwiftUI

@main
struct LedgerApp: App {
    @StateObject private var store = LedgerStore()

    var body: some Scene {
        WindowGroup {
            TabView {
                QuickAddView()
                    .tabItem {
                        Label("记账", systemImage: "plus.circle.fill")
                    }

                TransactionsView()
                    .tabItem {
                        Label("流水", systemImage: "list.bullet.rectangle")
                    }

                AskAIView()
                    .tabItem {
                        Label("问 AI", systemImage: "sparkles")
                    }

                SettingsView()
                    .tabItem {
                        Label("设置", systemImage: "gearshape")
                    }
            }
            .environmentObject(store)
        }
    }
}
