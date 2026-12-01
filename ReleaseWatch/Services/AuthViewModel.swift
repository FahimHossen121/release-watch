import Foundation
import Combine
import FirebaseAuth

@MainActor
final class AuthViewModel: ObservableObject {
    @Published private(set) var sessionID: String?
    @Published private(set) var email = ""
    @Published var errorMessage: String?
    @Published private(set) var isBusy = false
    var configured: Bool { FirebaseSetup.configured }
    var isDemo: Bool { sessionID == "local-demo" }
    private var listener: AuthStateDidChangeListenerHandle?

    init() {
        guard configured else { return }
        // Configured before this model is constructed; Auth.auth() is never called without an app.
        if let user = Auth.auth().currentUser { sessionID = user.uid; email = user.email ?? "" }
        listener = Auth.auth().addStateDidChangeListener { [weak self] _, user in
            Task { @MainActor in
                guard let self = self, !self.isDemo else { return }
                self.sessionID = user?.uid
                self.email = user?.email ?? ""
            }
        }
    }

    func authenticate(email input: String, password: String, register: Bool) async {
        guard configured, !isBusy else { return }
        let cleanEmail = input.trimmingCharacters(in: .whitespacesAndNewlines)
        guard cleanEmail.contains("@"), !password.isEmpty else {
            errorMessage = "Enter your email address and password."; return
        }
        guard !register || password.count >= 6 else {
            errorMessage = "Use at least 6 characters for your password."; return
        }
        errorMessage = nil; isBusy = true
        defer { isBusy = false }
        do {
            let result: AuthDataResult
            if register { result = try await Auth.auth().createUser(withEmail: cleanEmail, password: password) }
            else { result = try await Auth.auth().signIn(withEmail: cleanEmail, password: password) }
            sessionID = result.user.uid; email = result.user.email ?? cleanEmail
        } catch { errorMessage = error.localizedDescription }
    }

    func enterDemo() {
        guard !isBusy else { return }
        errorMessage = nil; email = "Local Demo"; sessionID = "local-demo"
    }

    func signOut() {
        do {
            if !isDemo && configured { try Auth.auth().signOut() }
            sessionID = nil; email = ""; errorMessage = nil
        } catch { errorMessage = error.localizedDescription }
    }
}
