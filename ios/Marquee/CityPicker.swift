import SwiftUI

/// Every city, A to Z and searchable. Used for browsing and for the home area.
struct CityPicker: View {
    @EnvironmentObject private var store: FeedStore
    @Environment(\.dismiss) private var dismiss
    @State private var query = ""

    var title: String
    var selected: String
    var onPick: (String) -> Void

    /// Every city A to Z. Search also matches the area, so "Texas" finds Austin and Houston.
    private var regions: [Region] {
        let term = query.trimmingCharacters(in: .whitespaces)
        return store.regions
            .filter { term.isEmpty || $0.name.localizedCaseInsensitiveContains(term) || ($0.area ?? "").localizedCaseInsensitiveContains(term) }
            .sorted { $0.name.localizedStandardCompare($1.name) == .orderedAscending }
    }

    var body: some View {
        NavigationStack {
            List {
                ForEach(regions) { region in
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
