import Foundation
import SwiftUI
#if os(iOS)
import UIKit
#endif

/// Scenester's own usage counter. Anonymous counts of what people do in the app (visits and
/// their length, shows opened, ticket taps, searches, saves...) go to heyscenester.app/api/events
/// and show up on the private heyscenester.app/stats page.
///
/// Nothing personal is sent: no names, emails, contacts or advertising IDs. The install ID is a
/// random number made on this phone, and turning "Share anonymous usage" off on the You page
/// stops sending and throws away anything waiting to go.
@MainActor
enum Analytics {
    private static var endpoint: URL {
        #if DEBUG
        // Test builds can point at a local server: defaults write <app> analytics.endpoint <url>.
        if let custom = UserDefaults.standard.string(forKey: "analytics.endpoint"), let url = URL(string: custom) { return url }
        #endif
        return URL(string: "https://heyscenester.app/api/events")!
    }
    private static let defaults = UserDefaults.standard
    private static let enabledKey = "analytics.enabled"
    private static let queueKey = "analytics.queue"

    struct Item: Codable {
        var n: String        // name
        var t: String        // ISO time
        var s: String        // session
        var c: String?       // city being browsed
        var p: [String: String]?
    }

    private struct Batch: Encodable {
        var install: String
        var version: String
        var build: String
        var events: [Item]
    }

    static var isEnabled: Bool {
        get { defaults.object(forKey: enabledKey) as? Bool ?? true }
        set {
            defaults.set(newValue, forKey: enabledKey)
            if !newValue { queue = []; save() }
        }
    }

    /// The city being browsed, attached to every event.
    static var region: String?

    private static var install: String = {
        if let id = UserDefaults.standard.string(forKey: "analytics.install") { return id }
        let id = UUID().uuidString.lowercased()
        UserDefaults.standard.set(id, forKey: "analytics.install")
        return id
    }()

    private static var session = UUID().uuidString.lowercased()
    private static var sessionStart: Date?
    private static var queue: [Item] = {
        guard let data = UserDefaults.standard.data(forKey: "analytics.queue") else { return [] }
        return (try? JSONDecoder().decode([Item].self, from: data)) ?? []
    }()
    private static var sending = false
    private static let iso = ISO8601DateFormatter()

    // MARK: Recording

    static func track(_ name: String, _ props: [String: String?] = [:]) {
        guard isEnabled else { return }
        let clean = props.compactMapValues { $0.flatMap { $0.isEmpty ? nil : String($0.prefix(200)) } }
        queue.append(Item(n: name, t: iso.string(from: Date()), s: session, c: region, p: clean.isEmpty ? nil : clean))
        // Kept small so an app that's never online doesn't pile up forever.
        if queue.count > 1000 { queue.removeFirst(queue.count - 1000) }
        save()
        if queue.count >= 25 { Task { await flush() } }
    }

    /// The common details of a show.
    static func show(_ event: Event, venue: Venue?) -> [String: String?] {
        ["event": event.id, "title": String(event.title.prefix(80)), "venue": venue?.name ?? event.venueId, "category": event.category]
    }

    static func ticket(_ event: Event, venue: Venue?, url: URL) {
        var props = show(event, venue: venue)
        props["host"] = host(url)
        if event.soldOut { props["sold_out"] = "1" }
        track("ticket", props)
    }

    static func link(_ kind: String, url: URL, _ extra: [String: String?] = [:]) {
        var props = extra
        props["kind"] = kind
        props["host"] = host(url)
        track("link", props)
    }

    static func host(_ url: URL) -> String? {
        guard var host = url.host?.lowercased() else { return nil }
        if host.hasPrefix("www.") { host.removeFirst(4) }
        return host
    }

    // MARK: Visits

    static func appBecameActive() {
        guard sessionStart == nil else { return }
        session = UUID().uuidString.lowercased()
        sessionStart = Date()
        if !defaults.bool(forKey: "analytics.firstOpenSent") {
            defaults.set(true, forKey: "analytics.firstOpenSent")
            track("first_open")
        }
        track("session_start", ["hour": String(Calendar.current.component(.hour, from: Date()))])
        Task { await flush() }
    }

    static func appWentToBackground() {
        guard let start = sessionStart else { return }
        sessionStart = nil
        track("session_end", ["secs": String(Int(Date().timeIntervalSince(start)))])
        #if os(iOS)
        // Ask iOS for a few seconds to send what's waiting.
        var task: UIBackgroundTaskIdentifier = .invalid
        task = UIApplication.shared.beginBackgroundTask { UIApplication.shared.endBackgroundTask(task) }
        Task {
            await flush()
            UIApplication.shared.endBackgroundTask(task)
        }
        #else
        Task { await flush() }
        #endif
    }

    // MARK: Sending

    static func flush() async {
        guard isEnabled, !sending, !queue.isEmpty else { return }
        sending = true
        defer { sending = false }
        let items = Array(queue.prefix(200))
        let info = Bundle.main.infoDictionary
        let version = "\(info?["CFBundleShortVersionString"] as? String ?? "?") (\(info?["CFBundleVersion"] as? String ?? "?"))"
        let batch = Batch(install: install, version: version, build: buildKind, events: items)
        var request = URLRequest(url: endpoint)
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.setValue("1", forHTTPHeaderField: "X-Scenester-App")
        request.timeoutInterval = 15
        guard let body = try? JSONEncoder().encode(batch) else { return }
        request.httpBody = body
        guard let (_, response) = try? await URLSession.shared.data(for: request),
              (response as? HTTPURLResponse)?.statusCode == 200 else { return }
        // Anything recorded while sending stays queued for next time.
        queue.removeFirst(min(items.count, queue.count))
        save()
        if queue.count >= 25 { await flush() }
    }

    private static func save() {
        if let data = try? JSONEncoder().encode(queue) { defaults.set(data, forKey: queueKey) }
    }

    /// Test builds are counted apart, so the stats page can leave them out.
    private static var buildKind: String {
        #if DEBUG
        return "debug"
        #else
        return Bundle.main.appStoreReceiptURL?.lastPathComponent == "sandboxReceipt" ? "testflight" : "store"
        #endif
    }
}

/// "Share anonymous usage" on the You page.
struct AnalyticsToggle: View {
    @State private var isOn = Analytics.isEnabled

    var body: some View {
        Toggle(isOn: $isOn) {
            VStack(alignment: .leading, spacing: 2) {
                Text("Share anonymous usage").font(.headline)
                Text("Counts like which shows get opened and how often ticket links are tapped, to help us improve Scenester. Never your name, email or contacts.")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }
        }
        .tint(Theme.accent)
        .onChange(of: isOn) { _, on in
            if !on { Analytics.track("analytics_off"); Task { await Analytics.flush(); Analytics.isEnabled = false } }
            else { Analytics.isEnabled = true }
        }
        .padding(12)
        .background(Theme.card, in: RoundedRectangle(cornerRadius: 14))
    }
}
