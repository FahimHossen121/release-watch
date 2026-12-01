import SwiftUI

@MainActor
struct AppRootView: View {
    @EnvironmentObject private var auth: AuthViewModel
    // This view owns the watchlist model. Children receive the same object.
    @StateObject private var watchlist = WatchlistViewModel()
    @State private var path = NavigationPath()

    var body: some View {
        Group {
            if auth.sessionID == nil {
                SignInView()
            } else {
                NavigationStack(path: $path) {
                    WatchlistView(model: watchlist) { id in
                        path.append(id)
                    }
                    .navigationDestination(for: String.self) { id in
                        ReleaseDetailView(model: watchlist, entryID: id)
                    }
                }
            }
        }
        .task { connectSession() }
        .onChange(of: auth.sessionID) { _ in connectSession() }
    }

    private func connectSession() {
        path = NavigationPath()
        watchlist.connect(sessionID: auth.sessionID, demo: auth.isDemo)
    }
}

@MainActor
struct SignInView: View {
    @EnvironmentObject private var auth: AuthViewModel
    @State private var email = ""
    @State private var password = ""
    @State private var registering = false

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(spacing: 24) {
                    VStack(spacing: 12) {
                        Image(systemName: "tag")
                            .font(.system(size: 54, weight: .semibold))
                            .foregroundColor(.indigo)
                        Text("Release Watch").font(.largeTitle.bold())
                        Text("Follow the tools you use.")
                            .foregroundColor(.secondary)
                    }
                    .padding(.top, 40)

                    VStack(spacing: 14) {
                        TextField("Email", text: $email)
                            .keyboardType(.emailAddress)
                            .textContentType(.emailAddress)
                            .textInputAutocapitalization(.never)
                            .autocorrectionDisabled()
                            .padding()
                            .background(Color(.secondarySystemBackground))
                            .cornerRadius(12)
                        SecureField("Password", text: $password)
                            .textContentType(registering ? .newPassword : .password)
                            .padding()
                            .background(Color(.secondarySystemBackground))
                            .cornerRadius(12)
                        if !auth.configured {
                            NoticeView(text: FirebaseSetup.message, icon: "info.circle")
                        }
                        if let message = auth.errorMessage {
                            NoticeView(text: message, icon: "exclamationmark.circle", warning: true)
                        }
                        Button {
                            Task { await auth.authenticate(email: email, password: password, register: registering) }
                        } label: {
                            HStack {
                                if auth.isBusy { ProgressView().tint(.white) }
                                Text(registering ? "Create Account" : "Sign In")
                                    .frame(maxWidth: .infinity)
                            }
                            .padding(.vertical, 7)
                        }
                        .buttonStyle(.borderedProminent)
                        .disabled(!auth.configured || auth.isBusy)
                        Button(registering ? "Already registered? Sign In" : "Create Account") {
                            registering.toggle()
                            auth.errorMessage = nil
                        }
                        .disabled(auth.isBusy)
                    }
                    Divider()
                    VStack(spacing: 8) {
                        Button("Explore Local Demo") { auth.enterDemo() }
                            .buttonStyle(.bordered)
                            .disabled(auth.isBusy)
                        Text("No account. Saves only on this device.")
                            .font(.footnote).foregroundColor(.secondary)
                    }
                }
                .padding(24)
                .frame(maxWidth: 520)
                .frame(maxWidth: .infinity)
            }
        }
    }
}

struct NoticeView: View {
    let text: String
    var icon = "info.circle"
    var warning = false

    var body: some View {
        Label(text, systemImage: icon)
            .font(.footnote)
            .foregroundColor(warning ? .orange : .secondary)
            .frame(maxWidth: .infinity, alignment: .leading)
            .padding(12)
            .background(Color(.secondarySystemBackground))
            .cornerRadius(10)
    }
}
