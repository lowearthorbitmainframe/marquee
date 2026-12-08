import AuthenticationServices
import SwiftUI
#if os(iOS)
import MediaPlayer
#endif

struct YouView: View {
    @EnvironmentObject private var store: FeedStore
    @EnvironmentObject private var taste: TasteStore

    /// Saved shows from the loaded city, plus copies of ones saved in other cities.
    private var saved: [Event] {
        let here = store.events.filter { taste.profile.savedEvents.contains($0.id) }
        let hereIds = Set(here.map(\.id))
        let cutoff = Calendar.current.startOfDay(for: Date())
        let elsewhere = (taste.profile.savedShows ?? [:]).values
            .filter { taste.profile.savedEvents.contains($0.event.id) && !hereIds.contains($0.event.id) && $0.regionId != store.regionId }
            .map(\.event)
            .filter { ($0.end ?? $0.start) >= cutoff }
        return (here + elsewhere).sorted { $0.start < $1.start }
    }

    /// "Bay Area" under a saved show from a city other than the one loaded.
    private func otherCity(_ event: Event) -> String? {
        guard let show = taste.profile.savedShows?[event.id], show.regionId != store.regionId else { return nil }
        return show.regionName
    }

    /// Where the city picker sits in the visible screen (0 = top, 1 = bottom), tracked so that
    /// switching cities, which changes the sections above it, doesn't move it under your finger.
    @State private var regionAnchor = UnitPoint(x: 0.5, y: 0.3)
    @State private var regionTop: CGFloat = 0
    @State private var scrollFrame: CGRect = .zero
    @State private var holdRegionUntil = Date.distantPast
    @State private var frozenRegionTop: CGFloat = 0

    var body: some View {
        NavigationStack {
            ScrollViewReader { proxy in
            ScrollView {
                VStack(alignment: .leading, spacing: 24) {
                    CenteredScreenTitle(text: "You")
                    VStack(alignment: .leading, spacing: 10) {
                        SectionHeader(title: "Saved shows")
                        if saved.isEmpty {
                            Text("Tap the heart on a show to keep it here.")
                                .font(.subheadline)
                                .foregroundStyle(.secondary)
                        }
                        ForEach(saved) { EventLink(event: $0, reason: otherCity($0), showsDate: true) }
                    }
                    NewShowsSection()
                    YourArtistsShows()
                    RegionSection {
                        // Freeze where the picker is now, then keep it there while the new city loads.
                        if scrollFrame.height > 0 {
                            regionAnchor = UnitPoint(x: 0.5, y: (regionTop - scrollFrame.minY) / scrollFrame.height)
                        }
                        frozenRegionTop = regionTop
                        holdRegionUntil = Date().addingTimeInterval(4)
                    }
                    // A one-point marker at the picker's top, so the anchor places its top exactly.
                    .background(alignment: .top) { Color.clear.frame(height: 1).id(Self.regionID) }
                    .onGeometryChange(for: CGFloat.self) { $0.frame(in: .global).minY } action: { top in
                        regionTop = top
                        // The anchor is measured against the whole scroll view, but scrolling works within
                        // the area below the top bar, so the first restore can land a little off. Nudge it.
                        guard Date() < holdRegionUntil, scrollFrame.height > 0, abs(top - frozenRegionTop) > 1 else { return }
                        regionAnchor.y += (frozenRegionTop - top) / scrollFrame.height
                        var instant = Transaction()
                        instant.disablesAnimations = true
                        withTransaction(instant) { proxy.scrollTo(Self.regionID, anchor: regionAnchor) }
                    }
                    AlertsSection()
                    ArtistsEditor()
                    GenresEditor(collapsible: true)
                    HiddenArtistsSection()
                    FeedbackSection()
                    AnalyticsToggle()
                    StatusSection()
                }
                .padding(16)
            }
            .onGeometryChange(for: CGRect.self) { $0.frame(in: .global) } action: { scrollFrame = $0 }
            .onChange(of: "\(store.regionId)-\(store.events.count)-\(saved.count)") {
                guard Date() < holdRegionUntil else { return }
                var instant = Transaction()
                instant.disablesAnimations = true
                withTransaction(instant) { proxy.scrollTo(Self.regionID, anchor: regionAnchor) }
            }
            }
            .screenBackground()
            .screenTitle("You")
            .marqueeDestinations()
        }
    }

    private static let regionID = "region-picker"
}

struct RegionSection: View {
    @EnvironmentObject private var store: FeedStore
    @EnvironmentObject private var taste: TasteStore

    /// Called just before switching cities.
    var willSwitch: () -> Void = {}

    private enum Picking: String, Identifiable { case browse, home; var id: String { rawValue } }
    @State private var picking: Picking?
    /// Cities switched to recently, newest first, for one-tap switching back.
    @AppStorage("regions.recent") private var recentIds = ""

    private var recentRegions: [Region] {
        recentIds.split(separator: ",").map(String.init).filter { $0 != store.regionId }
            .compactMap { id in store.regions.first { $0.id == id } }.prefix(4).map { $0 }
    }

    private func switchTo(_ id: String) {
        guard id != store.regionId else { return }
        var ids = recentIds.split(separator: ",").map(String.init).filter { $0 != store.regionId && $0 != id }
        ids.insert(store.regionId, at: 0)
        recentIds = ids.prefix(6).joined(separator: ",")
        willSwitch()
        Task { await store.switchRegion(to: id) }
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            SectionHeader(title: "Browsing", subtitle: "Your artists, venues and saved shows come with you")
            Button {
                picking = .browse
            } label: {
                HStack {
                    VStack(alignment: .leading, spacing: 2) {
                        Text(store.regionName).font(.title3.weight(.bold))
                        if let area = store.regions.first(where: { $0.id == store.regionId })?.area {
                            Text(area).font(.footnote).foregroundStyle(.secondary)
                        }
                    }
                    Spacer()
                    Text("Change city").font(.subheadline.weight(.semibold)).foregroundStyle(Theme.accent)
                    Image(systemName: "chevron.right").font(.footnote).foregroundStyle(.secondary)
                }
                .padding(14)
                .background(Theme.card, in: RoundedRectangle(cornerRadius: 12))
            }
            .buttonStyle(.plain)
            let recent = recentRegions
            if !recent.isEmpty {
                FlowLayout {
                    ForEach(recent) { region in
                        Chip(title: region.name, isOn: false) { switchTo(region.id) }
                    }
                }
            }
            HStack {
                Text("Home area").font(.subheadline.weight(.semibold))
                Spacer()
                Button {
                    picking = .home
                } label: {
                    HStack(spacing: 4) {
                        Text(store.regions.first { $0.id == taste.profile.alertRegion }?.name ?? "Los Angeles")
                        Image(systemName: "chevron.up.chevron.down").font(.caption2)
                    }
                    .font(.subheadline.weight(.medium))
                    .frame(minHeight: 44)
                }
            }
            Text("New show alerts only cover your home area.")
                .font(.footnote)
                .foregroundStyle(.secondary)
        }
        .sheet(item: $picking) { mode in
            CityPicker(title: mode == .home ? "Home area" : "Choose a city",
                       selected: mode == .home ? taste.profile.alertRegion : store.regionId) { id in
                if mode == .home { taste.profile.homeRegion = id } else { switchTo(id) }
            }
        }
    }
}

struct AlertsSection: View {
    @EnvironmentObject private var taste: TasteStore

    @State private var denied = false

    private var isOn: Binding<Bool> {
        Binding(
            get: { taste.profile.alertsEnabled == true },
            set: { wantsAlerts in
                if !wantsAlerts {
                    taste.profile.alertsEnabled = false
                    return
                }
                Task {
                    let allowed = await Alerts.requestPermission()
                    Analytics.track("alerts", ["on": allowed ? "1" : "0", "from": "you"])
                    taste.profile.alertsEnabled = allowed
                    denied = !allowed
                }
            }
        )
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Toggle(isOn: isOn) {
                VStack(alignment: .leading, spacing: 2) {
                    Text("New show alerts").font(.headline)
                    let count = taste.profile.watchedArtistKeys.count
                    Text("Watching \(count) \(count == 1 ? "artist" : "artists") from your library, follows and hearted shows")
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                }
            }
            .tint(Theme.accent)
            if denied {
                Text("Notifications are off for Scenester. Turn them on in Settings to get alerts.")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }
        }
        .padding(12)
        .background(Theme.card, in: RoundedRectangle(cornerRadius: 14))
    }
}

/// Doubles as a way to check a library import: every row is an artist it found.
struct YourArtistsShows: View {
    @EnvironmentObject private var store: FeedStore
    @EnvironmentObject private var taste: TasteStore

    @State private var showsAll = false

    private let previewCount = 5

    var body: some View {
        let result = taste.profile.shows(in: store.feed)
        if !taste.profile.favoriteArtists.isEmpty || !taste.profile.importedArtists.isEmpty {
            VStack(alignment: .leading, spacing: 10) {
                SectionHeader(title: "Your artists in \(store.city?.name ?? "town")", subtitle: subtitle(result))
                ForEach(showsAll ? result.events : Array(result.events.prefix(previewCount))) {
                    EventLink(event: $0, showsDate: true)
                }
                if result.events.count > previewCount {
                    Button(showsAll ? "Show fewer" : "Show all \(result.events.count)") { showsAll.toggle() }
                        .frame(maxWidth: .infinity, minHeight: 44)
                }
            }
        }
    }

    private func subtitle(_ result: (events: [Event], artists: Set<String>)) -> String {
        if result.events.isEmpty { return "None of your artists have listed shows yet" }
        let shows = result.events.count == 1 ? "1 upcoming show" : "\(result.events.count) upcoming shows"
        return "\(result.artists.count) of your artists, \(shows)"
    }
}

/// The first-run sheet: venues, then music.
struct SetupView: View {
    @EnvironmentObject private var store: FeedStore
    @EnvironmentObject private var taste: TasteStore
    @Environment(\.dismiss) private var dismiss

    @State private var showsAllVenues = false

    /// The busiest rooms first; the long tail waits behind "Show all".
    private var venues: [Venue] {
        let sorted = store.venues.sorted { (store.showCounts[$0.id] ?? 0) > (store.showCounts[$1.id] ?? 0) }
        return showsAllVenues ? sorted : Array(sorted.prefix(24))
    }

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 24) {
                    VStack(alignment: .leading, spacing: 10) {
                        SectionHeader(title: "Your venues", subtitle: "Their shows come first")
                        FlowLayout {
                            ForEach(venues) { venue in
                                Chip(title: venue.name, isOn: taste.profile.followedVenues.contains(venue.id)) {
                                    taste.toggleVenue(venue.id)
                                }
                            }
                        }
                        if store.venues.count > 24 {
                            Button(showsAllVenues ? "Show fewer" : "Show all \(store.venues.count) venues") { showsAllVenues.toggle() }
                                .frame(minHeight: 44)
                        }
                    }
                    ArtistsEditor()
                    GenresEditor()
                }
                .padding(16)
            }
            .screenBackground()
            .navigationTitle("What do you like?")
            .inlineTitle()
            .toolbar {
                ToolbarItem(placement: .confirmationAction) {
                    Button("Done") {
                        taste.profile.finishedSetup = true
                        dismiss()
                    }
                }
            }
        }
    }
}

struct ArtistsEditor: View {
    @EnvironmentObject private var taste: TasteStore
    @Environment(\.webAuthenticationSession) private var webAuthenticationSession
    @State private var importingSpotify = false

    @State private var draft = ""
    @State private var importMessage: String?

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            SectionHeader(title: "Artists you love", subtitle: "Musicians and comedians. Used for For You, alerts and bands like them")

            HStack(spacing: 8) {
                TextField("Add an artist or comedian", text: $draft)
                    .textFieldStyle(.roundedBorder)
                    .submitLabel(.done)
                    .onSubmit(add)
                Button("Add", action: add)
                    .buttonStyle(.bordered)
                    .disabled(draft.trimmingCharacters(in: .whitespaces).isEmpty)
            }

            ForEach(suggestions, id: \.name) { suggestion in
                Button {
                    draft = suggestion.name
                    add()
                } label: {
                    HStack {
                        Image(systemName: "plus.circle")
                        Text(suggestion.name)
                        Spacer()
                        Text(suggestion.kind).font(.caption).foregroundStyle(.secondary)
                    }
                    .frame(minHeight: 36)
                }
                .buttonStyle(.plain)
            }

            if !taste.profile.favoriteArtists.isEmpty {
                FlowLayout {
                    ForEach(taste.profile.favoriteArtists, id: \.self) { artist in
                        Chip(title: artist, isOn: true) { taste.toggleFavorite(artist) }
                            .accessibilityHint("Removes this artist")
                    }
                }
            }

            #if os(iOS)
            Button {
                Task { await importLibrary() }
            } label: {
                Label("Import from Apple Music library", systemImage: "music.note.list")
                    .frame(maxWidth: .infinity, minHeight: 44)
            }
            .buttonStyle(.bordered)
            #endif

            if SpotifyImport.isAvailable {
                Button {
                    Task { await importSpotify() }
                } label: {
                    Label(importingSpotify ? "Reading your Spotify library…" : "Import from Spotify", systemImage: "waveform")
                        .frame(maxWidth: .infinity, minHeight: 44)
                }
                .buttonStyle(.bordered)
                .disabled(importingSpotify)
            }

            if !taste.profile.allImportedArtists.isEmpty {
                Button {
                    showsLibrary = true
                } label: {
                    HStack {
                        Label(librarySummary, systemImage: "checklist")
                        Spacer()
                        Image(systemName: "chevron.right").foregroundStyle(.secondary)
                    }
                    .frame(maxWidth: .infinity, minHeight: 44)
                }
                .buttonStyle(.bordered)
            }
            if let synced = taste.profile.librarySyncedAt, !taste.profile.importedArtists.isEmpty {
                Text("Checked for new artists \(synced.formatted(.relative(presentation: .named))). Scenester checks again about once a week.")
                    .font(.footnote)
                    .foregroundStyle(.secondary)
            }
            if SpotifyImport.isConnected {
                Button("Disconnect Spotify") {
                    SpotifyImport.disconnect()
                    taste.profile.spotifyArtists = nil
                }
                .font(.footnote)
                .frame(minHeight: 44)
            }
            if let importMessage {
                Text(importMessage).font(.footnote).foregroundStyle(.secondary)
            }
        }
        .sheet(isPresented: $showsLibrary) { LibraryArtistsView() }
    }

    @EnvironmentObject private var store: FeedStore
    @State private var showsLibrary = false

    private var librarySummary: String {
        let all = taste.profile.allImportedArtists.count
        let off = all - taste.profile.importedArtists.count
        let base = "\(all) artists from your library"
        return off > 0 ? base + " (\(off) off)" : base
    }

    /// Performers on upcoming shows (music, nightlife and comedy) whose names match what's typed.
    private var suggestions: [(name: String, kind: String)] {
        let key = ArtistKey.make(draft)
        guard key.count >= 2 else { return [] }
        var seen = Set<String>()
        var found: [(name: String, kind: String)] = []
        for event in store.events where [.music, .party, .comedy].contains(event.kind) {
            for name in event.artists {
                let nameKey = ArtistKey.make(name)
                guard nameKey.hasPrefix(key), !taste.isFavorite(name), seen.insert(nameKey).inserted else { continue }
                found.append((name, event.kind == .comedy ? "Comedian" : "Artist"))
                if found.count == 4 { return found }
            }
        }
        return found
    }

    private func add() {
        let name = draft.trimmingCharacters(in: .whitespaces)
        guard !name.isEmpty else { return }
        if !taste.isFavorite(name) { taste.toggleFavorite(name) }
        draft = ""
    }

    private func importSpotify() async {
        importingSpotify = true
        defer { importingSpotify = false }
        do {
            let names = try await SpotifyImport.artists(using: webAuthenticationSession)
            taste.profile.spotifyArtists = names
            taste.profile.librarySyncedAt = Date()
            Analytics.track("music_connect", ["service": "spotify", "artists": String(names.count)])
            importMessage = names.isEmpty ? "No artists found in that Spotify library." : nil
        } catch SpotifyImport.ImportError.cancelled {
            importMessage = nil
        } catch {
            importMessage = error.localizedDescription
        }
    }

    #if os(iOS)
    private func importLibrary() async {
        let status = await withCheckedContinuation { continuation in
            MPMediaLibrary.requestAuthorization { continuation.resume(returning: $0) }
        }
        guard status == .authorized else {
            importMessage = "Allow Media & Apple Music access in Settings to import."
            return
        }
        let names = (MPMediaQuery.artists().collections ?? []).compactMap { $0.representativeItem?.artist }
        taste.profile.libraryArtists = Array(Set(names)).sorted()
        taste.profile.librarySyncedAt = Date()
        Analytics.track("music_connect", ["service": "apple_music", "artists": String(Set(names).count)])
        importMessage = names.isEmpty ? "No artists found. Check that Sync Library is on in the Music section of Settings." : nil
    }
    #endif
}

struct GenresEditor: View {
    @EnvironmentObject private var store: FeedStore
    @EnvironmentObject private var taste: TasteStore

    private var groups: [(title: String, genres: [String])] {
        [("Music", store.genres), ("Film", EventTags.filmTags), ("Comedy", EventTags.comedyTags)]
    }

    private var everyGenre: Set<String> { Set(groups.flatMap(\.genres)) }

    /// On the You page the long genre list folds away; setup always shows it.
    var collapsible = false
    @AppStorage("you.genresExpanded") private var expanded = false

    private var showsGenres: Bool { !collapsible || expanded }

    private var selectedSummary: String {
        let count = taste.profile.genres.intersection(everyGenre).count
        return count == 0 ? "None selected" : "\(count) selected"
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack {
                if collapsible {
                    Button {
                        withAnimation(.easeInOut(duration: 0.25)) { expanded.toggle() }
                    } label: {
                        HStack(alignment: .firstTextBaseline, spacing: 10) {
                            SectionHeader(title: "Genres", subtitle: selectedSummary)
                                .fixedSize()
                            Image(systemName: "chevron.down")
                                .font(.subheadline.weight(.semibold))
                                .rotationEffect(.degrees(expanded ? 0 : -90))
                                .foregroundStyle(.secondary)
                        }
                        .contentShape(Rectangle())
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel("Genres, \(selectedSummary)")
                    .accessibilityHint(expanded ? "Collapses the genre list" : "Shows the genre list")
                } else {
                    SectionHeader(title: "Genres")
                }
                Spacer()
                if showsGenres {
                    Button("Select all") { taste.profile.genres.formUnion(everyGenre) }
                        .disabled(everyGenre.isSubset(of: taste.profile.genres))
                    Button("Clear") { taste.profile.genres.removeAll() }
                        .disabled(taste.profile.genres.isEmpty)
                        .padding(.leading, 12)
                }
            }
            .font(.subheadline.weight(.medium))
            if showsGenres {
            ForEach(groups, id: \.title) { group in
                if !group.genres.isEmpty {
                    VStack(alignment: .leading, spacing: 8) {
                        Text(group.title).font(.subheadline.weight(.semibold)).foregroundStyle(.secondary)
                        FlowLayout {
                            ForEach(group.genres, id: \.self) { genre in
                                Chip(title: EventTags.label(genre), isOn: taste.profile.genres.contains(genre)) { taste.toggleGenre(genre) }
                            }
                        }
                    }
                }
            }
            }
        }
    }
}

/// Artists you gave a thumbs down. Tap one to see their shows again.
struct HiddenArtistsSection: View {
    @EnvironmentObject private var taste: TasteStore

    var body: some View {
        let hidden = taste.profile.dislikedArtists ?? []
        if !hidden.isEmpty {
            VStack(alignment: .leading, spacing: 10) {
                SectionHeader(title: "Hidden artists", subtitle: "Their shows don't appear. Tap one to bring them back.")
                FlowLayout {
                    ForEach(hidden, id: \.self) { artist in
                        Chip(title: artist, isOn: false) { taste.toggleDisliked(artist) }
                            .accessibilityHint("Shows this artist again")
                    }
                }
            }
        }
    }
}

/// Shows that alerts told you about, newest first.
struct NewShowsSection: View {
    @EnvironmentObject private var store: FeedStore
    @State private var showsAll = false
    private let previewCount = 10

    var body: some View {
        let events = AlertHistory.recentEvents(in: store.feed)
        VStack(alignment: .leading, spacing: 10) {
            SectionHeader(title: "Newly announced", subtitle: "From your alerts in the last two weeks")
            if events.isEmpty {
                Text("Nothing yet. When an alert finds a new show by one of your artists, it lands here.")
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
            }
            ForEach(showsAll ? events : Array(events.prefix(previewCount))) { EventLink(event: $0, showsDate: true) }
            if events.count > previewCount {
                Button(showsAll ? "Show fewer" : "Show all \(events.count)") { showsAll.toggle() }
                    .frame(maxWidth: .infinity, minHeight: 44)
            }
        }
    }
}

struct StatusSection: View {
    @EnvironmentObject private var store: FeedStore

    private var failed: [SourceStatus] { (store.feed?.sources ?? []).filter { !$0.ok } }

    /// Venue names for sources that read one venue ("The Echo"), not their internal IDs; sources
    /// covering many venues (a ticketing site) are counted instead.
    private var olderListingsNote: String {
        let names = failed.compactMap { store.venuesById[$0.source]?.name }
        let others = failed.count - names.count
        var parts = names
        if others > 0 { parts.append(others == 1 ? "one ticketing site" : "\(others) ticketing sites") }
        return "Showing the most recent listings we have for " + ListFormatter.localizedString(byJoining: parts) + "."
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            FreshnessFooter()
            if !failed.isEmpty {
                Text(olderListingsNote)
                    .font(.footnote)
                    .foregroundStyle(.secondary)
                    .frame(maxWidth: .infinity)
            }
        }
    }
}
