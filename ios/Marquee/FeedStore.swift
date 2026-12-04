import Foundation

enum FeedConfig {
    /// Where the scraper publishes each region's feed and the list of regions.
    /// The app falls back to the Los Angeles snapshot bundled at build time.
    static let publishedURL = "https://raw.githubusercontent.com/lowearthorbitmainframe/marquee/main/data/"
    #if DEBUG
    /// Debug builds can read unpublished feeds: launch with `-feedBaseURL file:///path/to/data/`.
    static var baseURL: String { UserDefaults.standard.string(forKey: "feedBaseURL") ?? publishedURL }
    #else
    static let baseURL = publishedURL
    #endif
    static let refreshInterval: TimeInterval = 60 * 60
    static let defaultRegion = Region(id: "los-angeles", name: "Los Angeles")

    static func feedURL(for region: String) -> URL? { URL(string: baseURL + region + ".json") }
    static var regionsURL: URL? { URL(string: baseURL + "regions.json") }
}

struct Region: Codable, Hashable, Identifiable {
    var id: String
    var name: String
    /// Where the city sits in the picker ("West Coast", "Midwest"...); optional for older lists.
    var area: String?
    var lat: Double?
    var lon: Double?
}

@MainActor
final class FeedStore: ObservableObject {
    @Published private(set) var feed: Feed?
    @Published private(set) var isRefreshing = false
    @Published private(set) var lastError: String?
    @Published private(set) var regions: [Region] = [FeedConfig.defaultRegion]
    @Published private(set) var regionId: String

    private let defaults: UserDefaults

    /// `region` loads a specific region, as background alert checks do for your home area.
    init(defaults: UserDefaults = .standard, region: String? = nil) {
        self.defaults = defaults
        regionId = region ?? defaults.string(forKey: "region") ?? FeedConfig.defaultRegion.id
        if let data = defaults.data(forKey: "regions"), let saved = try? JSONDecoder().decode([Region].self, from: data) {
            regions = saved
        }
    }

    private(set) var venuesById: [String: Venue] = [:]
    private(set) var eventsByDay: [Date: [Event]] = [:]
    /// Worked out once per feed, so lists of venues stay fast.
    private(set) var showCounts: [String: Int] = [:]
    private(set) var venueKinds: [String: Set<EventCategory>] = [:]
    /// Each venue's kinds of events, most frequent first.
    private(set) var venueKindOrder: [String: [EventCategory]] = [:]
    private(set) var calendar = Calendar(identifier: .gregorian)
    private var lastChecked: Date?

    private static let decoder: JSONDecoder = {
        let decoder = JSONDecoder()
        decoder.dateDecodingStrategy = .iso8601
        return decoder
    }()

    private var cacheURL: URL {
        FileManager.default.urls(for: .cachesDirectory, in: .userDomainMask)[0]
            .appendingPathComponent("feed-\(regionId).json")
    }

    var regionName: String { regions.first { $0.id == regionId }?.name ?? feed?.city.name ?? "LA" }

    var city: City? { feed?.city }
    var venues: [Venue] { feed?.venues ?? [] }
    var events: [Event] { feed?.events ?? [] }

    var sortedDays: [Date] { eventsByDay.keys.sorted() }

    /// Music genres for the Browse filter: only from acts playing music or dance nights, so a
    /// comedian's or film's genre never shows up as a music genre.
    var genres: [String] {
        var values = Set<String>()
        for event in events where event.kind == .music || event.kind == .party {
            for artist in event.artists {
                if let genre = info(forArtist: artist)?.genre { values.insert(genre) }
            }
        }
        return values.sorted()
    }

    func loadLocal() {
        if let data = try? Data(contentsOf: cacheURL), let cached = try? Self.decoder.decode(Feed.self, from: data) {
            install(cached)
        } else if let url = Bundle.main.url(forResource: regionId, withExtension: "json"),
                  let data = try? Data(contentsOf: url) {
            do {
                install(try Self.decoder.decode(Feed.self, from: data))
            } catch {
                lastError = "Couldn't read the show list."
            }
        }
    }

    @discardableResult
    func refreshIfNeeded() async -> Bool {
        if let lastChecked, Date().timeIntervalSince(lastChecked) < FeedConfig.refreshInterval { return false }
        return await refresh()
    }

    /// Returns true when a newer feed was installed.
    @discardableResult
    func refresh() async -> Bool {
        guard let url = FeedConfig.feedURL(for: regionId) else { return false }
        isRefreshing = true
        defer { isRefreshing = false }
        await refreshRegions()
        do {
            let (data, _) = try await URLSession.shared.data(from: url)
            let fresh = try Self.decoder.decode(Feed.self, from: data)
            try? data.write(to: cacheURL, options: .atomic)
            install(fresh)
            lastChecked = Date()
            lastError = nil
            return true
        } catch {
            lastError = "Couldn't update. Showing the last saved list."
            return false
        }
    }

    private func refreshRegions() async {
        guard let url = FeedConfig.regionsURL,
              let (data, _) = try? await URLSession.shared.data(from: url),
              let fresh = try? JSONDecoder().decode([Region].self, from: data), !fresh.isEmpty else { return }
        regions = fresh
        defaults.set(data, forKey: "regions")
    }

    func switchRegion(to id: String) async {
        guard id != regionId else { return }
        regionId = id
        defaults.set(id, forKey: "region")
        feed = nil
        lastChecked = nil
        loadLocal()
        await refresh()
    }

    func install(_ feed: Feed) {
        var calendar = Calendar(identifier: .gregorian)
        calendar.timeZone = feed.city.timeZone
        self.calendar = calendar
        venuesById = Dictionary(feed.venues.map { ($0.id, $0) }, uniquingKeysWith: { first, _ in first })
        eventsByDay = Dictionary(grouping: feed.events) { calendar.startOfDay(for: $0.start) }
        showCounts = feed.events.reduce(into: [:]) { $0[$1.venueId, default: 0] += 1 }
        venueKinds = feed.events.reduce(into: [:]) { $0[$1.venueId, default: []].formUnion($1.kinds) }
        let kindCounts = feed.events.reduce(into: [String: [EventCategory: Int]]()) { $0[$1.venueId, default: [:]][$1.kind, default: 0] += 1 }
        venueKindOrder = kindCounts.mapValues { counts in counts.sorted { $0.value > $1.value }.map(\.key) }
        self.feed = feed
    }

    func venue(for event: Event) -> Venue? { venuesById[event.venueId] ?? savedFromElsewhere[event.id]?.venue }

    /// Saved shows from other cities, kept in step with your profile by RootView, so their
    /// venue and local time still show while another city is loaded.
    @Published var savedFromElsewhere: [String: SavedShow] = [:]

    /// The time zone a show's times are shown in: its own city's.
    func timeZone(for event: Event) -> TimeZone {
        if let saved = savedFromElsewhere[event.id], saved.regionId != regionId, let zone = TimeZone(identifier: saved.timeZone) {
            return zone
        }
        return city?.timeZone ?? .current
    }

    func info(forArtist name: String) -> ArtistInfo? { feed?.artists[ArtistKey.make(name)] }

    func genres(for event: Event) -> [String] {
        var seen = Set<String>()
        return event.artists.compactMap { info(forArtist: $0)?.genre }.filter { seen.insert($0).inserted }
            + EventTags.tags(for: event)
    }

    /// Artists you disliked, kept in step with your taste by RootView.
    @Published var hiddenArtistKeys: Set<String> = []

    func isHidden(_ event: Event) -> Bool { Hidden.hides(event, disliked: hiddenArtistKeys) }

    func events(on day: Date) -> [Event] {
        (eventsByDay[calendar.startOfDay(for: day)] ?? []).filter { !isHidden($0) }
    }

    /// Museum exhibitions open on this day, other than ones opening that day (those are listed as events).
    func exhibitions(on day: Date) -> [Event] {
        let start = calendar.startOfDay(for: day)
        return (feed?.events ?? [])
            .filter { $0.isOnView(start, calendar: calendar) && calendar.startOfDay(for: $0.start) != start }
            .sorted { ($0.end ?? $0.start) < ($1.end ?? $1.start) }
    }

    var today: Date { calendar.startOfDay(for: Date()) }
}
