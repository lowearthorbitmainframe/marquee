import SwiftUI

/// The first-launch tour. Each page shows the feature with the person's own city's live
/// listings (tonight's real shows, the busiest local rooms), then hands off to setup.
/// It can be replayed from the You page.
struct IntroView: View {
    @EnvironmentObject private var store: FeedStore
    @Environment(\.dismiss) private var dismiss

    /// Replays from the You page skip the city step's guess and end without setup.
    var isReplay = false
    var onFinish: () -> Void = {}

    @State private var page = 0
    @State private var picksCity = false
    @State private var guessedCity = false

    private let pageCount = 6

    var body: some View {
        VStack(spacing: 0) {
            HStack {
                Spacer()
                // Kept in place on the last page so the layout doesn't jump.
                Button("Skip", action: finish)
                    .font(.subheadline.weight(.semibold))
                    .frame(minWidth: 44, minHeight: 44)
                    .opacity(page < pageCount - 1 ? 1 : 0)
                    .disabled(page == pageCount - 1)
            }
            .padding(.horizontal, 16)

            TabView(selection: $page) {
                welcome.tag(0)
                tonight.tag(1)
                forYou.tag(2)
                venues.tag(3)
                keepTrack.tag(4)
                getStarted.tag(5)
            }
            .tabViewStyle(.page(indexDisplayMode: .always))
            .indexViewStyle(.page(backgroundDisplayMode: .always))

            Button {
                if page < pageCount - 1 {
                    withAnimation { page += 1 }
                } else {
                    finish()
                }
            } label: {
                Text(page < pageCount - 1 ? "Next" : (isReplay ? "Done" : "Pick your artists and venues"))
                    .font(.headline)
                    .frame(maxWidth: .infinity, minHeight: 50)
                    .background(Theme.accent, in: RoundedRectangle(cornerRadius: 14))
                    .foregroundStyle(Theme.onAccent)
            }
            .buttonStyle(.plain)
            .padding(.horizontal, 24)
            .padding(.bottom, 12)
        }
        .screenBackground()
        .sheet(isPresented: $picksCity) {
            CityPicker(title: "Choose your city", selected: store.regionId) { id in
                guessedCity = false
                Task { await store.switchRegion(to: id) }
            }
        }
        .task { guessCity() }
    }

    private func finish() {
        Analytics.track(isReplay ? "intro_replay_done" : "intro_done", ["page": String(page), "skipped": page < pageCount - 1 ? "1" : "0"])
        onFinish()
        dismiss()
    }

    // MARK: Pages

    private var welcome: some View {
        IntroPage(symbol: "sparkles", title: "Everything happening tonight",
                  text: "Live music, comedy, film, theater, dance nights and exhibitions, from the big rooms to the little ones, all in one list.") {
            VStack(spacing: 10) {
                Text(guessedCity ? "Your city, from your time zone" : "Your city")
                    .font(.caption.weight(.semibold))
                    .foregroundStyle(.secondary)
                Button {
                    picksCity = true
                } label: {
                    HStack {
                        Image(systemName: "mappin.and.ellipse")
                        Text(cityName).font(.title3.weight(.bold))
                        Image(systemName: "chevron.down").font(.footnote.weight(.bold))
                    }
                    .padding(.horizontal, 18)
                    .frame(minHeight: 48)
                    .background(Theme.card, in: Capsule())
                }
                .buttonStyle(.plain)
                .accessibilityHint("Choose a different city")
                Text("\(store.regions.count) cities, from Seattle to Miami. Change anytime on the You page.")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
                    .multilineTextAlignment(.center)
            }
        }
    }

    private var tonight: some View {
        IntroPage(symbol: "calendar", title: headline,
                  text: "Filter by kind of show, slide through the next 30 days, or tap the calendar to jump to any date. Tap Tonight to come back to today.") {
            if store.feed == nil {
                ProgressView().frame(height: 120)
            } else {
                VStack(spacing: 12) {
                    FlowLayout {
                        ForEach(categoryCounts, id: \.0) { category, count in
                            Label("\(category.label) \(count)", systemImage: category.symbol)
                                .font(.footnote.weight(.semibold))
                                .foregroundStyle(category.color)
                                .padding(.horizontal, 10)
                                .frame(minHeight: 30)
                                .background(category.color.opacity(Theme.style == .amber ? 0.16 : 0.2), in: Capsule())
                        }
                    }
                    Text("Each kind of show has its own color, so you can tell them apart at a glance. One of each:")
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                        .multilineTextAlignment(.center)
                        .padding(.top, 6)
                    ForEach(showcase) { event in
                        EventRow(event: event)
                            .allowsHitTesting(false)
                    }
                }
            }
        }
    }

    private var forYou: some View {
        IntroPage(symbol: "heart.text.square", title: "Shows picked for you",
                  text: "Import the artists in your Apple Music library, or add musicians and comedians yourself. Their shows, and shows by similar artists, rise to the top under For You.") {
            VStack(alignment: .leading, spacing: 12) {
                IntroPoint(symbol: "music.note.list", text: "Import from Apple Music in one tap")
                IntroPoint(symbol: "person.badge.plus", text: "Follow any band or comedian")
                IntroPoint(symbol: "hand.thumbsdown", text: "Hide an artist you'd rather not see")
                if headlinerCount > 0 {
                    IntroPoint(symbol: "waveform", text: "\(headlinerCount.formatted()) artists play \(cityName) in the next 30 days")
                }
            }
        }
    }

    private var venues: some View {
        IntroPage(symbol: "building.columns", title: "Follow your rooms",
                  text: "Follow the venues you love and their shows come first. Every venue has its full calendar a tap away.") {
            if store.feed == nil {
                ProgressView().frame(height: 120)
            } else {
                VStack(spacing: 8) {
                    Text("Busiest in \(cityName) right now")
                        .font(.caption.weight(.semibold))
                        .foregroundStyle(.secondary)
                    FlowLayout {
                        ForEach(topVenues) { venue in
                            Text(venue.name)
                                .font(.footnote.weight(.semibold))
                                .padding(.horizontal, 10)
                                .frame(minHeight: 30)
                                .background(Theme.card, in: Capsule())
                        }
                    }
                }
            }
        }
    }

    private var keepTrack: some View {
        IntroPage(symbol: "bell.badge", title: "Never miss a show",
                  text: "Scenester sells nothing and takes no cut: every ticket button goes to the venue or its official seller.") {
            VStack(alignment: .leading, spacing: 12) {
                IntroPoint(symbol: "heart", text: "Save shows with a heart")
                IntroPoint(symbol: "calendar.badge.plus", text: "Add a show to your calendar")
                IntroPoint(symbol: "square.and.arrow.up", text: "Share it with friends")
                IntroPoint(symbol: "bell", text: "Get an alert when an artist you follow announces a new date nearby")
                IntroPoint(symbol: "magnifyingglass", text: "Search every show by artist, venue or genre")
            }
        }
    }

    private var getStarted: some View {
        IntroPage(symbol: "lock.shield", title: "Free, with no account",
                  text: isReplay
                    ? "Your artists, venues and saved shows stay on your phone."
                    : "Your artists, venues and saved shows stay on your phone. Next, pick a few venues and artists so For You knows what you like. You can skip it and do it later on the You page.") {
            EmptyView()
        }
    }

    // MARK: Live data

    private var cityName: String {
        store.regions.first { $0.id == store.regionId }?.name ?? store.city?.name ?? "your city"
    }

    /// Tonight, unless tonight is nearly over; then tomorrow, so the page isn't empty.
    private var showcaseDay: Date {
        let tonight = store.events(on: store.today).filter { !$0.cancelled && $0.start > Date() }
        if tonight.count >= 3 { return store.today }
        return store.calendar.date(byAdding: .day, value: 1, to: store.today) ?? store.today
    }

    private var isToday: Bool { store.calendar.isDate(showcaseDay, inSameDayAs: store.today) }

    private var dayEvents: [Event] { store.events(on: showcaseDay).filter { !$0.cancelled } }

    private var headline: String {
        let count = dayEvents.count
        guard store.feed != nil, count > 0 else { return "Tonight, at a glance" }
        return "\(count.formatted()) shows \(isToday ? "tonight" : "tomorrow") in \(cityName)"
    }

    private var categoryCounts: [(EventCategory, Int)] {
        let counts = dayEvents.reduce(into: [EventCategory: Int]()) { $0[$1.kind, default: 0] += 1 }
        return EventCategory.filters.compactMap { category in counts[category].map { (category, $0) } }
    }

    /// One show of each kind, to show off the color coding: from the showcase day if it has
    /// one, otherwise the next one in the coming two weeks. Shows with a picture come first.
    private var showcase: [Event] {
        let order: [EventCategory] = [.music, .comedy, .theater, .film, .party, .museum]
        let byPicture: (Event, Event) -> Bool = { ($0.image != nil ? 0 : 1, $0.start) < ($1.image != nil ? 0 : 1, $1.start) }
        let today = dayEvents.filter { $0.start > Date() }.sorted(by: byPicture)
        let end = store.calendar.date(byAdding: .day, value: 14, to: store.today) ?? store.today
        let soon = store.events.filter { !$0.cancelled && $0.start > Date() && $0.start < end && !store.isHidden($0) }.sorted(by: byPicture)
        return order.compactMap { kind in today.first { $0.kind == kind } ?? soon.first { $0.kind == kind } }
    }

    private var topVenues: [Venue] {
        Array(store.venues.sorted { (store.showCounts[$0.id] ?? 0) > (store.showCounts[$1.id] ?? 0) }.prefix(8))
    }

    private var headlinerCount: Int {
        guard let end = store.calendar.date(byAdding: .day, value: 30, to: store.today) else { return 0 }
        return Set(store.events.filter { $0.start < end && $0.kind == .music }.flatMap(\.artists)).count
    }

    /// A first-time guess at the city from the phone's time zone, only where the zone names
    /// one of Scenester's cities and no city has been chosen yet.
    private func guessCity() {
        guard !isReplay, UserDefaults.standard.string(forKey: "region") == nil else { return }
        let zones = [
            "America/Los_Angeles": "los-angeles", "America/Chicago": "chicago", "America/New_York": "new-york",
            "America/Denver": "denver", "America/Phoenix": "phoenix", "America/Boise": "boise",
            "America/Detroit": "detroit", "America/Indiana/Indianapolis": "indianapolis",
            "America/Kentucky/Louisville": "louisville",
        ]
        guard let id = zones[TimeZone.current.identifier] else { return }
        guessedCity = true
        if id != store.regionId {
            Task { await store.switchRegion(to: id) }
        }
    }
}

private struct IntroPage<Extra: View>: View {
    var symbol: String
    var title: String
    var text: String
    @ViewBuilder var extra: Extra

    var body: some View {
        ScrollView {
            VStack(spacing: 18) {
                Image(systemName: symbol)
                    .font(.system(size: 52, weight: .semibold))
                    .foregroundStyle(Theme.accent)
                    .padding(.top, 24)
                    .accessibilityHidden(true)
                Text(title)
                    .font(.title.weight(.bold))
                    .multilineTextAlignment(.center)
                Text(text)
                    .font(.body)
                    .foregroundStyle(.secondary)
                    .multilineTextAlignment(.center)
                extra
                    .padding(.top, 6)
            }
            .padding(.horizontal, 24)
            .padding(.bottom, 48)
            .frame(maxWidth: .infinity)
        }
    }
}

private struct IntroPoint: View {
    var symbol: String
    var text: String

    var body: some View {
        HStack(alignment: .firstTextBaseline, spacing: 12) {
            Image(systemName: symbol)
                .foregroundStyle(Theme.accent)
                .frame(width: 26)
                .accessibilityHidden(true)
            Text(text)
                .fixedSize(horizontal: false, vertical: true)
            Spacer(minLength: 0)
        }
    }
}
