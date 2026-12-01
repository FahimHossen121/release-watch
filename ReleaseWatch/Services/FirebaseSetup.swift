import Foundation
import FirebaseCore

enum FirebaseSetup {
    private(set) static var configured = false
    private(set) static var message = "Connect your Firebase project to enable email sign-in and cloud storage. Local Demo is available without Firebase."
    static func configure() {
        guard !configured else { return }
        guard let path = Bundle.main.path(forResource: "GoogleService-Info", ofType: "plist"),
              let options = FirebaseOptions(contentsOfFile: path) else { return }
        guard options.bundleID == Bundle.main.bundleIdentifier else {
            message = "Firebase bundle ID does not match this app. Register com.student.ReleaseWatch and replace GoogleService-Info.plist."
            return
        }
        FirebaseApp.configure(options: options)
        configured = true
    }
}
