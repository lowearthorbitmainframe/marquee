import MapKit
import SwiftUI

/// Every city, A to Z and searchable. Used for browsing and for the home area.
struct CityPicker: View {
    @EnvironmentObject private var store: FeedStore
    @Environment(\.dismiss) private var dismiss
    @State private var query = ""
    /// The covered city nearest to a town that isn't one of ours ("Santa Rosa" finds San Francisco).
    @State private var nearby: NearbyRegion?
    @State private var lookingUp = false

    var title: String
    var selected: String
    var onPick: (String) -> Void

    /// Every city A to Z. Search also matches the area, so "Texas" finds Austin and Houston.
    private var term: String { query.trimmingCharacters(in: .whitespaces) }

    private var regions: [Region] {
        return store.regions
            .filter { term.isEmpty || $0.name.localizedCaseInsensitiveContains(term) || ($0.area ?? "").localizedCaseInsensitiveContains(term) || alias(for: $0) != nil }
            .sorted { $0.name.localizedStandardCompare($1.name) == .orderedAscending }
    }

    /// The other name the search matched ("Oakland" for San Francisco), when the city's own name didn't.
    private func alias(for region: Region) -> String? {
        guard !term.isEmpty, !region.name.localizedCaseInsensitiveContains(term) else { return nil }
        return CityAliases.names[region.id]?.first { $0.localizedCaseInsensitiveContains(term) }
    }

    var body: some View {
        NavigationStack {
            List {
                if let nearby, !regions.contains(where: { $0.id == nearby.region.id }) {
                    Section {
                        regionRow(nearby.region, detail: nearby.detail)
                    } header: {
                        Text("Closest city we cover")
                    }
                }
                ForEach(regions) { region in
                    regionRow(region, detail: alias(for: region))
                }
                if regions.isEmpty && nearby == nil && !term.isEmpty {
                    Text(lookingUp ? "Looking for the closest city we cover…" : "No city we cover is near \u{201C}\(term)\u{201D} yet.")
                        .foregroundStyle(.secondary)
                        .listRowBackground(Color.clear)
                }
            }
            .searchable(text: $query, prompt: "Find a city or town")
            .task(id: query) { await findNearby() }
            .scrollContentBackground(.hidden)
            .screenBackground()
            .navigationTitle(title)
            .inlineTitle()
            .toolbar {
                ToolbarItem(placement: .cancellationAction) { Button("Cancel") { dismiss() } }
            }
        }
    }

    private func regionRow(_ region: Region, detail: String?) -> some View {
        Button {
            onPick(region.id)
            dismiss()
        } label: {
            HStack {
                VStack(alignment: .leading, spacing: 2) {
                    Text(region.name)
                    if let detail {
                        Text(detail).font(.footnote).foregroundStyle(.secondary)
                    }
                }
                Spacer()
                if region.id == selected {
                    Image(systemName: "checkmark").foregroundStyle(Theme.accent)
                }
            }
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
        .frame(minHeight: 36)
    }

    /// Looks the typed name up as a U.S. place and keeps the covered city whose center is
    /// closest, if it's within reach. Runs after a short pause in typing.
    private func findNearby() async {
        let term = self.term
        guard term.count >= 3 else {
            nearby = nil
            lookingUp = false
            return
        }
        lookingUp = true
        try? await Task.sleep(for: .milliseconds(350))
        guard !Task.isCancelled else { return }
        defer { if !Task.isCancelled { lookingUp = false } }
        let request = MKLocalSearch.Request()
        request.naturalLanguageQuery = term
        request.resultTypes = .address
        // The continental U.S., so "Portland" doesn't land in England.
        request.region = MKCoordinateRegion(center: CLLocationCoordinate2D(latitude: 39.5, longitude: -98.35),
                                            span: MKCoordinateSpan(latitudeDelta: 30, longitudeDelta: 62))
        let items = (try? await MKLocalSearch(request: request).start().mapItems) ?? []
        guard !Task.isCancelled else { return }
        nearby = items
            .filter { $0.placemark.isoCountryCode == "US" }
            .prefix(3)
            .compactMap { NearbyRegion(place: $0.placemark, regions: store.regions) }
            .first
    }
}

/// A covered city near a place the person typed, with a line saying how far it is.
struct NearbyRegion: Equatable {
    var region: Region
    var detail: String

    /// Regions reach about 50 miles from their center; a little more is allowed for towns on the edge.
    static let reachMiles = 75.0

    init?(place: MKPlacemark, regions: [Region]) {
        let here = CLLocation(latitude: place.coordinate.latitude, longitude: place.coordinate.longitude)
        let closest = regions
            .compactMap { region -> (Region, Double)? in
                guard let lat = region.lat, let lon = region.lon else { return nil }
                return (region, here.distance(from: CLLocation(latitude: lat, longitude: lon)) / 1609.34)
            }
            .min { $0.1 < $1.1 }
        guard let (region, miles) = closest, miles <= Self.reachMiles else { return nil }
        self.region = region
        let name = [place.locality ?? place.name, place.administrativeArea].compactMap { $0 }.joined(separator: ", ")
        self.detail = "Covers \(name)"
    }
}

/// Other names people type for a city we cover: the main cities inside a combined area, and
/// common short forms. Search matches these as well as the city's own name.
enum CityAliases {
    static let names: [String: [String]] = [
        "los-angeles": ["LA", "Hollywood", "Long Beach", "Pasadena", "Anaheim", "Orange County"],
        "bay-area": ["Bay Area", "SF Bay Area", "Oakland", "San Jose", "Berkeley", "SF"],
        "new-york": ["New York", "NYC", "Brooklyn", "Manhattan", "Queens", "Jersey City"],
        "dallas": ["Dallas", "Fort Worth", "Arlington", "Denton", "DFW"],
        "minneapolis": ["St. Paul", "Saint Paul", "Twin Cities"],
        "washington-dc": ["Washington", "DC", "D.C.", "Arlington VA", "Alexandria"],
        "tampa-bay": ["Tampa", "St. Petersburg", "St. Pete", "Clearwater"],
        "raleigh-durham": ["Raleigh", "Durham", "Chapel Hill", "Research Triangle"],
        "miami": ["Fort Lauderdale", "Miami Beach"],
        "phoenix": ["Tempe", "Scottsdale", "Mesa"],
        "seattle": ["Tacoma"],
        "boston": ["Cambridge", "Somerville"],
        "st-louis": ["Saint Louis"],
        "kansas-city": ["KC"],
        "detroit": ["Ann Arbor"],
        "denver": ["Boulder"],
        "salt-lake-city": ["SLC"],
        "las-vegas": ["Vegas"],
        "new-orleans": ["NOLA"],
        "oklahoma-city": ["OKC"],
        "honolulu": ["Oahu", "Waikiki", "Hawaii"],
        "anchorage": ["Alaska"],
        "el-paso": ["Las Cruces"],
        "albuquerque": ["Santa Fe", "ABQ"],
        "flagstaff": ["Sedona"],
        "colorado-springs": ["Pueblo"],
        "reno": ["Lake Tahoe", "Carson City"],
        "spokane": ["Coeur d'Alene"],
        "des-moines": ["Ames"],
        "omaha": ["Lincoln", "Council Bluffs"],
        "toledo": ["Bowling Green"],
        "grand-rapids": ["Kalamazoo"],
        "little-rock": ["Hot Springs"],
        "shreveport": ["Bossier City"],
        "jackson": ["Jackson Mississippi"],
        "birmingham": ["Tuscaloosa"],
        "montgomery": ["Auburn"],
        "mobile": ["Pensacola", "Gulf Shores"],
        "savannah": ["Hilton Head"],
        "charleston": ["Charleston South Carolina"],
        "columbia": ["Columbia South Carolina"],
        "greenville": ["Spartanburg", "Greenville South Carolina"],
        "greensboro": ["Greensboro", "Winston-Salem", "Winston Salem", "High Point"],
        "richmond": ["RVA"],
        "norfolk": ["Norfolk", "Virginia Beach", "Hampton Roads", "Newport News"],
        "jacksonville": ["St. Augustine", "Ponte Vedra"],
        "buffalo": ["Niagara Falls"],
        "syracuse": ["Ithaca"],
        "albany": ["Saratoga Springs", "Schenectady"],
        "hartford": ["New Haven", "Springfield MA"],
        "providence": ["Rhode Island", "Newport"],
        "portland-me": ["Portland Maine"],
        "burlington": ["Vermont"],
    ]
}
