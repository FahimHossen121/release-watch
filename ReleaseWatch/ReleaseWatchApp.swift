import SwiftUI

@main
@MainActor
struct ReleaseWatchApp: App {
    @StateObject private var auth: AuthViewModel

    init() {
        // Firebase must be configured before the authentication model asks for Auth.auth().
        FirebaseSetup.configure()
        _auth = StateObject(wrappedValue: AuthViewModel())
    }

    var body: some Scene {
        WindowGroup {
            AppRootView()
                .environmentObject(auth)
                .tint(.indigo)
        }
    }
}
