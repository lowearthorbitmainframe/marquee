import BackgroundTasks
import SwiftUI
import UserNotifications

@main
struct MarqueeApp: App {
    @StateObject private var store = FeedStore()
    @StateObject private var taste = TasteStore()
    @StateObject private var suggestions = SuggestionService()

    init() {
        UNUserNotificationCenter.current().delegate = NotificationPresenter.shared
        if let unselected = Theme.tabUnselected {
            // iOS 26's glass tab bar only honors colors set through a full appearance.
            let appearance = UITabBarAppearance()
            appearance.configureWithDefaultBackground()
            for item in [appearance.stackedLayoutAppearance, appearance.inlineLayoutAppearance, appearance.compactInlineLayoutAppearance] {
                item.normal.iconColor = unselected
                item.normal.titleTextAttributes = [.foregroundColor: unselected]
            }
            UITabBar.appearance().standardAppearance = appearance
            UITabBar.appearance().scrollEdgeAppearance = appearance
            UITabBar.appearance().unselectedItemTintColor = unselected
        }
        if let titleColor = Theme.titleColor {
            // Red, centered screen titles. The paragraph style centers the large title too.
            let centered = NSMutableParagraphStyle()
            centered.alignment = .center
            let bar = UINavigationBarAppearance()
            bar.configureWithTransparentBackground()
            bar.largeTitleTextAttributes = [.foregroundColor: titleColor, .paragraphStyle: centered]
            bar.titleTextAttributes = [.foregroundColor: titleColor]
            let scrolled = UINavigationBarAppearance()
            scrolled.configureWithDefaultBackground()
            scrolled.titleTextAttributes = [.foregroundColor: titleColor]
            scrolled.largeTitleTextAttributes = bar.largeTitleTextAttributes
            UINavigationBar.appearance().scrollEdgeAppearance = bar
            UINavigationBar.appearance().standardAppearance = scrolled
            UINavigationBar.appearance().compactAppearance = scrolled
        }
    }

    var body: some Scene {
        WindowGroup {
            RootView()
                .environmentObject(store)
                .environmentObject(taste)
                .environmentObject(suggestions)
                .tint(Theme.accent)
                .foregroundStyle(Theme.ink)
                .preferredColorScheme(Theme.style.isLight ? .light : .dark)
                .task {
                    store.loadLocal()
                    await suggestions.flush()
                    await refreshAndAlert()
                }
        }
        // iOS wakes the app now and then to look for newly announced shows.
        .backgroundTask(.appRefresh(Alerts.refreshTaskID)) {
            await MainActor.run { Self.scheduleRefresh() }
            await Self.backgroundCheck()
        }
    }

    @MainActor private func refreshAndAlert() async {
        if await store.refreshIfNeeded() {
            await Alerts.check(feed: store.feed, region: store.regionId, taste: taste.profile)
        }
    }

    @MainActor static func backgroundCheck() async {
        let taste = TasteStore()
        let store = FeedStore(region: taste.profile.alertRegion)
        store.loadLocal()
        if await store.refresh() {
            await Alerts.check(feed: store.feed, region: store.regionId, taste: taste.profile)
        }
    }

    @MainActor static func scheduleRefresh() {
        let request = BGAppRefreshTaskRequest(identifier: Alerts.refreshTaskID)
        request.earliestBeginDate = Date(timeIntervalSinceNow: 3 * 60 * 60)
        try? BGTaskScheduler.shared.submit(request)
    }
}

struct RootView: View {
    @EnvironmentObject private var taste: TasteStore
    @Environment(\.scenePhase) private var scenePhase
    @EnvironmentObject private var store: FeedStore
    @ObservedObject private var router = AlertRouter.shared
    @State private var tab = 0
    @State private var tonightReset = 0
    /// The first-launch tour; setup follows it.
    @AppStorage("introSeen") private var introSeen = false
    /// Shown by explicit state, not a computed binding: SwiftUI can call a binding's setter
    /// with false at launch, which once marked setup done before anyone saw it.
    @State private var showsIntro = false
    @State private var showsSetup = false

    /// Tapping Tonight, from another tab or again while on it, goes back to today.
    private var tabSelection: Binding<Int> {
        Binding(get: { tab }, set: { new in
            if new == 0 { tonightReset += 1 }
            if new != tab { Analytics.track("tab", ["tab": ["tonight", "", "venues", "you"][min(new, 3)]]) }
            tab = new
        })
    }

    /// iOS colors tab icons itself unless an icon brings its own color, so themes with a
    /// separate unselected color draw each icon pre-colored.
    @ViewBuilder private func tabLabel(_ title: String, _ symbol: String, _ index: Int) -> some View {
        if let unselected = Theme.tabUnselected, let image = UIImage(systemName: symbol) {
            let color = index == tab ? UIColor(Theme.tabSelected) : unselected
            Label { Text(title) } icon: { Image(uiImage: image.withTintColor(color, renderingMode: .alwaysOriginal)) }
        } else {
            Label(title, systemImage: symbol)
        }
    }

    var body: some View {
        // The tab bar takes its selected color from this tint; each screen gets the accent back.
        TabView(selection: tabSelection) {
            TonightView(resetToken: tonightReset)
                .tint(Theme.accent)
                .tabItem { tabLabel("Tonight", "sparkles", 0) }
                .tag(0)
            VenuesView()
                .tint(Theme.accent)
                .tabItem { tabLabel("Venues", "building.columns", 2) }
                .tag(2)
            YouView()
                .tint(Theme.accent)
                .tabItem { tabLabel("You", "person.crop.circle", 3) }
                .tag(3)
        }
        .tint(Theme.tabSelected)
        .onChange(of: store.regionId, initial: true) { old, id in
            Analytics.region = id
            if old != id { Analytics.track("city", ["from": old]) }
        }
        .onChange(of: scenePhase, initial: true) { _, phase in
            if phase == .active { Analytics.appBecameActive() }
            if phase == .background { Analytics.appWentToBackground() }
        }
        .onChange(of: scenePhase) { _, phase in
            if phase == .active {
                Task {
                    // New library artists first, so this refresh's alerts already watch them.
                    await LibrarySync.runIfDue(taste: taste)
                    if await store.refreshIfNeeded() {
                        await Alerts.check(feed: store.feed, region: store.regionId, taste: taste.profile)
                    }
                }
            } else if phase == .background {
                MarqueeApp.scheduleRefresh()
            }
        }
        .task {
            // iOS ignores a cover asked for on the very first frame.
            try? await Task.sleep(for: .milliseconds(400))
            if !introSeen && !taste.profile.finishedSetup { showsIntro = true }
        }
        .fullScreenCover(isPresented: $showsIntro, onDismiss: { introSeen = true }) {
            IntroView()
        }
        .onChange(of: setupIsDue, initial: true) { _, due in
            if due { showsSetup = true }
        }
        .sheet(isPresented: $showsSetup, onDismiss: {
            if !taste.profile.finishedSetup { Analytics.track("setup_done", ["artists": String(taste.profile.favoriteArtists.count), "venues": String(taste.profile.followedVenues.count)]) }
            taste.profile.finishedSetup = true
        }) {
            SetupView()
        }
        .sheet(item: $router.opened) { opened in
            NewShowsView(eventIds: opened.eventIds)
        }
        .onChange(of: router.opened?.id) { _, _ in
            if let opened = router.opened { Analytics.track("alert_opened", ["shows": String(opened.eventIds.count)]) }
            // Alerts are about your home area; show it so the new shows are there.
            if router.opened != nil, store.regionId != taste.profile.alertRegion {
                Task { await store.switchRegion(to: taste.profile.alertRegion) }
            }
        }
        // Asked once, after setup: testers didn't know alerts existed.
        .alert("Get alerts for new shows?", isPresented: alertsQuestion) {
            Button("Turn On") {
                Task {
                    taste.profile.alertsEnabled = await Alerts.requestPermission()
                    Analytics.track("alerts", ["on": taste.profile.alertsEnabled == true ? "1" : "0", "from": "prompt"])
                }
            }
            Button("Not Now", role: .cancel) {
                taste.profile.alertsEnabled = false
                Analytics.track("alerts", ["on": "0", "from": "prompt"])
            }
        } message: {
            Text("Scenester can let you know when artists from your music library, artists you follow, or bands from shows you've saved announce a new show in your home area. You can change this anytime on the You page.")
        }
        .onChange(of: taste.profile.dislikedKeys, initial: true) { _, keys in
            store.hiddenArtistKeys = keys
        }
        // Copy saved shows whenever a city's listings load or you save something, so they
        // stay on the You page while you browse elsewhere.
        .onChange(of: "\(store.regionId)-\(store.feed?.generatedAt.timeIntervalSince1970 ?? 0)-\(store.events.count)-\(taste.profile.savedEvents.count)", initial: true) {
            if let feed = store.feed { taste.carryOver(from: feed) }
            taste.rememberSaved(from: store)
            if store.feed != nil { taste.addHeadlinersOfSavedShows() }
        }
        .onChange(of: taste.profile.savedShows, initial: true) { _, shows in
            store.savedFromElsewhere = shows ?? [:]
        }
    }

    /// Shown once setup is done, to anyone who hasn't turned alerts on or off yet.
    private var alertsQuestion: Binding<Bool> {
        Binding(
            get: { taste.profile.finishedSetup && taste.profile.alertsEnabled == nil && store.feed != nil && router.opened == nil },
            set: { _ in }
        )
    }

    /// After the tour, once listings are loaded, for anyone who hasn't set up yet.
    private var setupIsDue: Bool {
        introSeen && !showsIntro && !taste.profile.finishedSetup && store.feed != nil
    }
}

/// What a tapped alert opens: the shows it announced, then anything else alerts found lately.
struct NewShowsView: View {
    @EnvironmentObject private var store: FeedStore
    @Environment(\.dismiss) private var dismiss

    var eventIds: [String]

    private var announced: [Event] {
        let wanted = Set(eventIds)
        return store.events.filter { wanted.contains($0.id) }.sorted { $0.start < $1.start }
    }

    private var earlier: [Event] {
        let wanted = Set(eventIds)
        return AlertHistory.recentEvents(in: store.feed).filter { !wanted.contains($0.id) }
    }

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 10) {
                    if !announced.isEmpty {
                        SectionHeader(title: announced.count == 1 ? "Just announced" : "\(announced.count) just announced")
                        ForEach(announced) { EventLink(event: $0, showsDate: true) }
                    }
                    if !earlier.isEmpty {
                        SectionHeader(title: "Earlier alerts").padding(.top, announced.isEmpty ? 0 : 14)
                        ForEach(earlier) { EventLink(event: $0, showsDate: true) }
                    }
                    if announced.isEmpty && earlier.isEmpty {
                        Text(store.isRefreshing ? "Loading the latest listings…" : "These shows aren't in the listings anymore.")
                            .foregroundStyle(.secondary)
                            .frame(maxWidth: .infinity, minHeight: 120)
                    }
                }
                .padding(16)
            }
            .screenBackground()
            .navigationTitle("New shows")
            .inlineTitle()
            .toolbar {
                ToolbarItem(placement: .confirmationAction) { Button("Done") { dismiss() } }
            }
            .marqueeDestinations()
        }
    }
}
