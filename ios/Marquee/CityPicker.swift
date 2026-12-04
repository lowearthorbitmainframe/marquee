import SwiftUI

/// Every city, grouped by area and searchable. Used for browsing and for the home area.
struct CityPicker: View {
    @EnvironmentObject private var store: FeedStore
    @Environment(\.dismiss) private var dismiss
    @State private var query = ""

    var title: String
    var selected: String
    var onPick: (String) -> Void

    static let areaOrder = ["West Coast", "Mountain & Desert", "Texas & Oklahoma", "Midwest", "South", "Northeast"]

    private var groups: [(area: String, regions: [Region])] {
        let term = query.trimmingCharacters(in: .whitespaces)
        let matching = store.regions.filter { term.isEmpty || $0.name.localizedCaseInsensitiveContains(term) || ($0.area ?? "").localizedCaseInsensitiveContains(term) }
        let byArea = Dictionary(grouping: matching) { $0.area ?? "More cities" }
        let order = Self.areaOrder + byArea.keys.filter { !Self.areaOrder.contains($0) }.sorted()
        return order.compactMap { area in
            guard let regions = byArea[area], !regions.isEmpty else { return nil }
            return (area, regions.sorted { $0.name.localizedStandardCompare($1.name) == .orderedAscending })
        }
    }

    var body: some View {
        NavigationStack {
            List {
                ForEach(groups, id: \.area) { group in
                    Section(group.area) {
                        ForEach(group.regions) { region in
                            Button {
                                onPick(region.id)
                                dismiss()
                            } label: {
                                HStack {
                                    Text(region.name)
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
                    }
                }
            }
            .searchable(text: $query, prompt: "Find a city")
            .scrollContentBackground(.hidden)
            .screenBackground()
            .navigationTitle(title)
            .inlineTitle()
            .toolbar {
                ToolbarItem(placement: .cancellationAction) { Button("Cancel") { dismiss() } }
            }
        }
    }
}
