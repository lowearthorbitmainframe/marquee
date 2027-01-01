"""The venues Marquee watches. To add a city, add a new entry to CITIES."""

TICKETMASTER_URL = "https://app.ticketmaster.com/discovery/v2/events.json"

# Cities that count as greater Los Angeles, including the nearer parts of Orange County.
GREATER_LA = [
    "Los Angeles", "Hollywood", "West Hollywood", "Inglewood", "Pasadena", "Long Beach", "Santa Monica",
    "Burbank", "Glendale", "Culver City", "North Hollywood", "Studio City", "Venice", "Pomona", "Universal City",
    "Santa Ana", "Anaheim", "Costa Mesa", "Garden Grove", "Fullerton", "Irvine", "Huntington Beach",
    # More of Orange County
    "Newport Beach", "Newport Coast", "Laguna Beach", "Laguna Hills", "Laguna Niguel", "San Juan Capistrano",
    "Dana Point", "San Clemente", "Mission Viejo", "Lake Forest", "Aliso Viejo", "Yorba Linda", "Orange", "Tustin",
    "Buena Park", "Brea", "Placentia", "La Habra", "Cypress", "Seal Beach", "Westminster", "Fountain Valley",
    "Los Alamitos", "Rancho Santa Margarita",
    # Ventura County
    "Ventura", "Oxnard", "Thousand Oaks", "Camarillo", "Simi Valley", "Ojai", "Moorpark", "Westlake Village",
    "Agoura Hills", "Port Hueneme", "Santa Paula", "Newbury Park",
    # Inland Empire, on the way to the desert
    "Riverside", "San Bernardino", "Ontario", "Rancho Cucamonga", "Redlands", "Temecula", "Corona", "Fontana",
]

# The Coachella Valley is its own Ticketmaster market, so it gets a city-by-city search.
COACHELLA_VALLEY = ["Palm Springs", "Indio", "Palm Desert", "Rancho Mirage", "Cathedral City", "La Quinta",
                    "Indian Wells", "Thermal", "Desert Hot Springs", "Coachella"]

# DICE city pages show only the soonest 20 or so shows per page, so genre pages
# reach further into raves, after-hours, hip hop, jazz and classical.
DICE_CATEGORIES = {
    "music/gig": "music", "music/dj": "party", "music/party": "party",
    "culture/comedy": "comedy", "culture/film": "film", "culture/theatre": "theater",
    "music/gig/hiphop": "music", "music/gig/rap": "music", "music/gig/jazz": "music",
    "music/gig/classical": "music", "music/gig/chamber": "music", "music/gig/experimental": "music",
    "music/dj/techno": "party", "music/dj/hard_techno": "party", "music/dj/house": "party",
    "music/dj/tech-house": "party", "music/dj/drumnbass": "party", "music/dj/bass": "party",
    "music/dj/hiphop": "party", "music/dj/afrohouse": "party", "music/dj/ukg": "party",
    "music/party/techno": "party", "music/party/house": "party", "music/party/hiphop": "party",
    "music/party/lgbtq+": "party",
}

# Each source is one fetch. `adapter` names a function in adapters.py.
LOS_ANGELES = {
    "id": "los-angeles",
    "name": "Los Angeles",
    "timezone": "America/Los_Angeles",
    "sources": [
        {"adapter": "troubadour", "url": "https://www.troubadour.com/", "venue": "troubadour"},
        {"adapter": "greek", "url": "https://www.lagreektheatre.com/", "venue": "greek-theatre"},
        {
            "adapter": "aeg",
            "url": "https://aegwebprod.blob.core.windows.net/json/events/19/events.json",
            "cities": GREATER_LA + COACHELLA_VALLEY,
        },
        {"adapter": "ticketweb_plugin", "url": "https://teragramballroom.com/calendar/", "venue": "teragram-ballroom"},
        {"adapter": "ticketweb_plugin", "url": "https://www.whiskyagogo.com/", "venue": "whisky-a-go-go"},
        {"adapter": "tessera", "url": "https://www.lodgeroomhlp.com/", "venue": "lodge-room"},
        {"adapter": "rockhouse", "url": "https://1720.la/", "venue": "1720"},
        {"adapter": "plot_cards", "url": "https://themintla.com/", "venue": "the-mint"},
        {"adapter": "table_listing", "url": "http://roadhouse.permanentrecordsla.com/", "venue": "permanent-records-roadhouse"},
        {"adapter": "eventbrite_organizer", "url": "https://www.eventbrite.com/o/npu-16532911902", "venue": "non-plus-ultra"},
        {"adapter": "squarespace_events", "url": "https://www.thesmell.org/events", "venue": "the-smell"},
        {"adapter": "squarespace_events", "url": "https://www.vibratogrilljazz.com/music", "venue": "vibrato-grill-jazz"},
        {"adapter": "live_nation", "url": "https://www.theveniceWest.com/", "venue": "the-venice-west"},
        {"adapter": "ticketweb_plugin", "url": "https://themoroccan.com/", "venue": "the-moroccan-lounge"},
        {"adapter": "ticketweb_plugin", "url": "https://gardenamp.com/", "venue": "garden-amphitheatre"},
        {"adapter": "eventbrite_organizer", "url": "https://www.eventbrite.com/o/the-wayfarer-20250596796", "venue": "the-wayfarer"},
        {"adapter": "tribe_events", "url": "https://www.vermonthollywood.com", "name": "The Vermont Hollywood"},
        {"adapter": "tribe_events", "url": "https://hollywoodforever.com", "name": "Hollywood Forever"},
        # Nightlife
        {"adapter": "club_events", "url": "https://exchangela.com/events/", "venue": "exchange-la", "category": "party"},
        {"adapter": "club_events", "url": "https://academy.la/events/", "venue": "academy-la", "category": "party"},
        {"adapter": "club_events", "url": "https://avalonhollywood.com/events/", "venue": "avalon-hollywood", "category": "party"},
        {
            "adapter": "dice_venues",
            "label": "dice.fm clubs",
            "url": "https://dice.fm/venue/",
            "venues": ["sound-nightclub-kxeo", "catch-one-e582"],
            "category": "party",
        },
        # Comedy
        {"adapter": "improv", "url": "https://improv.com/hollywood/calendar/", "venue": "hollywood-improv", "category": "comedy"},
        {"adapter": "improv", "url": "https://improv.com/brea/calendar/", "venue": "brea-improv", "category": "comedy"},
        {"adapter": "improv", "url": "https://improv.com/irvine/calendar/", "venue": "irvine-improv", "category": "comedy"},
        {"adapter": "laugh_factory", "url": "https://www.laughfactory.com/hollywood", "venue": "laugh-factory-hollywood", "category": "comedy"},
        {"adapter": "comedy_store", "url": "https://thecomedystore.com/calendar/by-month", "venue": "the-comedy-store", "category": "comedy"},
        {
            "adapter": "webflow_shows", "url": "https://calendar.dynastytypewriter.com/", "venue": "dynasty-typewriter",
            "card": "w-dyn-item", "title": "uui-heading-xxsmall-2", "category": "comedy",
        },
        {
            "adapter": "json_ld_cards", "url": "https://www.hahacomedyclub.com/calendar", "venue": "ha-ha-comedy-club",
            "card": 'class="event-item w-dyn-item"', "category": "comedy",
        },
        {"adapter": "punchup", "url": "https://thecomedychateau.com/calendar", "venue": "the-comedy-chateau", "category": "comedy"},
        # Suggested in the app, November 2026
        {"adapter": "thundertix", "url": "https://thebakedpotato.thundertix.com", "venue": "the-baked-potato"},
        {"adapter": "ical_feed", "url": "https://harvardandstone.com/events.ics", "venue": "harvard-and-stone"},
        # Valley, Westside and Pasadena stages
        {
            "adapter": "live_nation", "label": "the canyon", "url": "https://wheremusicmeetsthesoul.com/",
            "locations": {
                "The Canyon - Agoura Hills": "the-canyon-agoura-hills",
                "The Saban Theatre - Beverly Hills": "saban-theatre",
                "Redondo Beach Performing Arts Center": "redondo-beach-performing-arts-center",
            },
            "category": "music",
        },
        {"adapter": "live_nation", "url": "https://thewallis.org", "venue": "the-wallis"},
        {"adapter": "stagey", "url": "https://whitefire.stagey.net/schedule", "venue": "whitefire-theatre", "category": "theater"},
        {"adapter": "onstage411", "label": "hudson theatres", "url": "https://www.onstage411.com/newsite/show/plays.asp?skin_show_id=32.6134&show_id=6134", "venue": "hudson-theatres", "category": "theater"},
        {
            "adapter": "spektrix", "label": "a noise within", "client": "anoisewithin", "rooms": ".",
            "site": "https://www.anoisewithin.org/", "venue": "a-noise-within", "category": "theater",
        },
        # Museums: exhibitions on view and dated programs
        {"adapter": "museum_cards", "label": "the broad", "url": "https://www.thebroad.org/events", "venue": "the-broad", "card": 'class="card-main"', "all_dates": True},
        {"adapter": "museum_cards", "label": "lacma", "url": "https://www.lacma.org/art/exhibitions/current", "venue": "lacma", "card": "<article data-history-node-id", "kind": "exhibition"},
        {
            "adapter": "json_ld_exhibitions", "label": "getty", "url": "https://www.getty.edu/exhibitions/", "venue": "getty-center",
            "elsewhere": {"getty-villa": "https://www.getty.edu/visit/villa"},
        },
        {"adapter": "museum_cards", "label": "hammer exhibitions", "url": "https://hammer.ucla.edu/exhibitions/on-view", "venue": "hammer-museum", "card": "page-teaser__preview", "kind": "exhibition"},
        {"adapter": "museum_cards", "label": "hammer programs", "url": "https://hammer.ucla.edu/programs-events", "venue": "hammer-museum", "card": 'class="result-item__information"'},
        {"adapter": "museum_cards", "label": "moca exhibitions", "url": "https://www.moca.org/exhibitions", "venue": "moca-grand-avenue", "card": 'href="/exhibitions/', "kind": "exhibition"},
        {"adapter": "museum_cards", "label": "moca programs", "url": "https://www.moca.org/events", "venue": "moca-grand-avenue", "card": 'href="/events/'},
        {"adapter": "museum_cards", "label": "academy museum", "url": "https://www.academymuseum.org/en/exhibitions/current", "venue": "academy-museum", "card": 'href="/exhibitions/', "kind": "exhibition"},
        # Jazz and classical
        {"adapter": "ticketweb_plugin", "url": "https://catalinajazzclub.com/", "venue": "catalina-jazz-club"},
        {"adapter": "wix_events", "url": "https://www.samfirstbar.com/", "venue": "sam-first"},
        {"adapter": "colburn", "url": "https://colburnschool.edu/calendar/", "venue": "colburn-school", "category": "music"},
        # Film
        {"adapter": "new_beverly", "url": "https://thenewbev.com/schedule/", "venue": "new-beverly-cinema", "category": "film"},
        {"adapter": "nightjar_cinema", "url": "https://vidiotsfoundation.org/coming-soon/", "venue": "vidiots", "category": "film"},
        {"adapter": "nightjar_cinema", "url": "https://thefridacinema.org/coming-soon/", "venue": "the-frida-cinema", "category": "film"},
        {"adapter": "alamo", "url": "https://drafthouse.com/s/mother/v2/schedule/market/los-angeles", "venue": "alamo-drafthouse-dtla", "category": "film"},
        {"adapter": "cinematheque", "label": "american cinematheque", "url": "https://www.americancinematheque.com/wp-json/wp/v2/event", "category": "film"},
        # Theater
        {"adapter": "live_nation", "url": "https://www.broadwayinhollywood.com/events", "venue": "pantages-theatre", "category": "theater"},
        {"adapter": "tribe_events", "url": "https://www.pasadenaplayhouse.org", "venue": "pasadena-playhouse", "name": "Pasadena Playhouse", "category": "theater"},
        {"adapter": "la_opera", "url": "https://www.laopera.org/whats-on/by-date", "venue": "dorothy-chandler-pavilion", "category": "theater"},
        {"adapter": "geffen", "url": "https://www.geffenplayhouse.org/tickets/", "venue": "geffen-playhouse", "category": "theater"},
        {"adapter": "cap_ucla", "label": "cap ucla", "url": "https://cap.ucla.edu/calendar", "category": "theater"},
        {
            "adapter": "spektrix", "label": "los angeles ballet", "client": "laballet", "presenter": "Los Angeles Ballet",
            "site": "https://www.losangelesballet.org/", "venue": "los-angeles-ballet-center", "category": "theater",
        },
        {
            "adapter": "spektrix", "label": "latino theater company", "client": "latinotheater", "rooms": r"^theat(er|re) \d",
            "site": "https://www.latinotheaterco.org/", "venue": "los-angeles-theatre-center", "category": "theater",
        },
        {
            "adapter": "la_phil",
            "label": "la phil",
            "url": "https://www.hollywoodbowl.com/api/event-instances.json",
            "venues": ["Hollywood Bowl", "The Ford", "Walt Disney Concert Hall"],
        },
        {
            "adapter": "dice_venues",
            "label": "dice.fm venues",
            "url": "https://dice.fm/venue/",
            "venues": [
                "zebulon-y8bv", "los-globos-a6w7", "gold-diggers-n2mq", "the-airliner-7r7v",
                "alexs-bar-mqp9", "el-cid-ven7", "brain-dead-studios-xlna", "the-virgil-39bl", "oblivion-mxobr",
                "high-tide-6nk3", "sid-the-cat-auditorium-2wr5m", "2220-arts--archives-bdyv", "grand-star-jazz-club-6kx8",
                "kiss-kiss-bang-bang-la-w79p", "milkys-l8v5b", "the-grayson-bar-yovqr", "townhouse-venice-d8ve",
                "now-instant-image-hall-bb5wg", "the-vermont-hollywood-35kl", "the-mint-5ggd",
                "permanent-records-roadhouse-olyg", "1720-mvpw",
            ],
        },
        # Orange County (found via feverup.com's Orange County pages)
        {"adapter": "ticketweb_widget", "url": "https://thecoachhouse.com/concert-schedule/", "venue": "the-coach-house", "category": "music"},
        {"adapter": "live_nation", "url": "https://www.scr.org/", "venue": "south-coast-repertory", "category": "theater"},
        {"adapter": "fever", "label": "fever candlelight oc", "url": "https://feverup.com/en/orange-county/candlelight", "category": "music"},
        {"adapter": "squarespace_events", "url": "https://themuck.org/program", "venue": "the-muckenthaler"},
        {"adapter": "squarespace_events", "label": "muckenthaler events", "url": "https://themuck.org/new-events", "venue": "the-muckenthaler"},
        {"adapter": "event_booking", "url": "https://www.bowers.org/index.php/programs", "venue": "bowers-museum",
         "categories": {"5": "music", "8": "film", "2": "museum", "3": "museum", "4": "museum", "6": "museum", "11": "museum"}},
        {"adapter": "audienceview", "url": "https://www.thebarclay.org/Online/article/allevents", "venue": "irvine-barclay-theatre", "category": "theater"},
        # City-wide sources run last, so a venue's own listing wins any duplicate.
        {
            "adapter": "dice_city",
            "label": "dice.fm city",
            "url": "https://dice.fm/browse/losangeles-5982e13c613de866017c3e3a",
            "categories": DICE_CATEGORIES,
        },
        {
            "adapter": "ticketmaster",
            "url": "https://app.ticketmaster.com/discovery/v2/events.json",
            "dma": 324,
            "cities": GREATER_LA,
        },
        {
            "adapter": "ticketmaster", "label": "ticketmaster coachella valley", "url": TICKETMASTER_URL,
            "places": [(city, "CA") for city in COACHELLA_VALLEY], "cities": COACHELLA_VALLEY,
            # Few shows per town, so one search covers the whole year.
            "months": 1, "window_days": 366,
        },
    ],
    # Venues the AEG feed adds on its own come with an address but no map pin.
    "venues": {
        "the-muckenthaler": {"name": "The Muckenthaler Cultural Center", "neighborhood": "Fullerton", "address": "1201 W Malvern Ave, Fullerton, CA 92833", "url": "https://themuck.org/"},
        "bowers-museum": {"name": "Bowers Museum", "neighborhood": "Santa Ana", "address": "2002 N Main St, Santa Ana, CA 92706", "url": "https://www.bowers.org/"},
        "irvine-barclay-theatre": {"name": "Irvine Barclay Theatre", "neighborhood": "Irvine", "address": "4242 Campus Dr, Irvine, CA 92612", "url": "https://www.thebarclay.org/"},
        "the-coach-house": {"name": "The Coach House", "neighborhood": "San Juan Capistrano", "address": "33157 Camino Capistrano, San Juan Capistrano, CA 92675", "url": "https://thecoachhouse.com/"},
        "south-coast-repertory": {"name": "South Coast Repertory", "neighborhood": "Costa Mesa", "address": "655 Town Center Dr, Costa Mesa, CA 92626", "url": "https://www.scr.org/"},
        "echoplex": {"name": "Echoplex", "neighborhood": "Echo Park", "address": "1154 Glendale Blvd, Los Angeles, CA 90026", "lat": 34.0778, "lon": -118.2600, "url": "https://www.theecho.com/shows/rooms/echoplex"},
        "the-belasco": {"name": "The Belasco", "neighborhood": "Downtown", "url": "https://www.thebelasco.com/shows"},
        "the-peppermint-club": {"name": "The Peppermint Club", "neighborhood": "Beverly Grove", "url": "https://www.peppermintclub.com/shows"},
        "the-observatory": {"name": "The Observatory", "neighborhood": "Santa Ana", "url": "https://www.observatoryoc.com/shows"},
        "the-venice-west": {"name": "The Venice West", "neighborhood": "Venice", "url": "https://www.theveniceWest.com/"},
        "the-moroccan-lounge": {"name": "The Moroccan Lounge", "neighborhood": "Arts District", "address": "901 E 1st St, Los Angeles, CA 90012", "url": "https://themoroccan.com/"},
        "garden-amphitheatre": {"name": "Garden Amphitheatre", "neighborhood": "Garden Grove", "address": "12762 Main St, Garden Grove, CA 92840", "url": "https://gardenamp.com/"},
        "vibrato-grill-jazz": {"name": "Vibrato Grill Jazz", "neighborhood": "Bel Air", "address": "2930 N Beverly Glen Cir, Los Angeles, CA 90077", "url": "https://www.vibratogrilljazz.com/music"},
        "the-wayfarer": {"name": "The Wayfarer", "neighborhood": "Costa Mesa", "address": "843 W 19th St, Costa Mesa, CA 92627", "url": "https://wayfarercm.com/"},
        "exchange-la": {"name": "Exchange LA", "neighborhood": "Downtown", "address": "618 S Spring St, Los Angeles, CA 90014", "url": "https://exchangela.com/events/"},
        "academy-la": {"name": "Academy LA", "neighborhood": "Hollywood", "address": "6021 Hollywood Blvd, Los Angeles, CA 90028", "url": "https://academy.la/events/"},
        "avalon-hollywood": {"name": "Avalon Hollywood", "neighborhood": "Hollywood", "address": "1735 Vine St, Los Angeles, CA 90028", "url": "https://avalonhollywood.com/events/"},
        "hollywood-improv": {"name": "Hollywood Improv", "neighborhood": "Hollywood", "address": "8162 Melrose Ave, Los Angeles, CA 90046", "url": "https://improv.com/hollywood/"},
        "brea-improv": {"name": "Brea Improv", "neighborhood": "Brea", "address": "180 S Brea Blvd, Brea, CA 92821", "url": "https://improv.com/brea/"},
        "irvine-improv": {"name": "Irvine Improv", "neighborhood": "Irvine", "address": "527 Spectrum Center Dr, Irvine, CA 92618", "url": "https://improv.com/irvine/"},
        "the-comedy-store": {"name": "The Comedy Store", "neighborhood": "West Hollywood", "address": "8433 W Sunset Blvd, West Hollywood, CA 90069", "url": "https://thecomedystore.com/calendar"},
        "dynasty-typewriter": {"name": "Dynasty Typewriter", "neighborhood": "Westlake", "address": "2511 Wilshire Blvd, Los Angeles, CA 90057", "url": "https://www.dynastytypewriter.com/"},
        "the-broad": {"name": "The Broad", "neighborhood": "Downtown", "address": "221 S Grand Ave, Los Angeles, CA 90012", "url": "https://www.thebroad.org/"},
        "lacma": {"name": "LACMA", "neighborhood": "Miracle Mile", "address": "5905 Wilshire Blvd, Los Angeles, CA 90036", "url": "https://www.lacma.org/"},
        "getty-center": {"name": "Getty Center", "neighborhood": "Brentwood", "address": "1200 Getty Center Dr, Los Angeles, CA 90049", "url": "https://www.getty.edu/"},
        "getty-villa": {"name": "Getty Villa", "neighborhood": "Pacific Palisades", "address": "17985 Pacific Coast Hwy, Pacific Palisades, CA 90272", "url": "https://www.getty.edu/visit/villa/"},
        "hammer-museum": {"name": "Hammer Museum", "neighborhood": "Westwood", "address": "10899 Wilshire Blvd, Los Angeles, CA 90024", "url": "https://hammer.ucla.edu/"},
        "moca-grand-avenue": {"name": "MOCA Grand Avenue", "neighborhood": "Downtown", "address": "250 S Grand Ave, Los Angeles, CA 90012", "url": "https://www.moca.org/"},
        "academy-museum": {"name": "Academy Museum of Motion Pictures", "neighborhood": "Miracle Mile", "address": "6067 Wilshire Blvd, Los Angeles, CA 90036", "url": "https://www.academymuseum.org/"},
        "the-baked-potato": {"name": "The Baked Potato", "neighborhood": "Studio City", "address": "3787 Cahuenga Blvd, Studio City, CA 91604", "url": "https://www.thebakedpotato.com/"},
        "harvard-and-stone": {"name": "Harvard & Stone", "neighborhood": "East Hollywood", "address": "5221 Hollywood Blvd, Los Angeles, CA 90027", "url": "https://harvardandstone.com/"},
        "ha-ha-comedy-club": {"name": "Ha Ha Comedy Club", "neighborhood": "North Hollywood", "address": "4712 Lankershim Blvd, North Hollywood, CA 91602", "url": "https://www.hahacomedyclub.com/"},
        "the-comedy-chateau": {"name": "The Comedy Chateau", "neighborhood": "North Hollywood", "address": "4615 Lankershim Blvd, North Hollywood, CA 91602", "url": "https://thecomedychateau.com/"},
        "the-canyon-agoura-hills": {"name": "The Canyon", "neighborhood": "Agoura Hills", "address": "28912 Roadside Dr, Agoura Hills, CA 91301", "url": "https://wheremusicmeetsthesoul.com/"},
        "saban-theatre": {"name": "Saban Theatre", "neighborhood": "Beverly Hills", "address": "8440 Wilshire Blvd, Beverly Hills, CA 90211", "url": "https://wheremusicmeetsthesoul.com/"},
        "redondo-beach-performing-arts-center": {"name": "Redondo Beach Performing Arts Center", "neighborhood": "Redondo Beach", "address": "1935 Manhattan Beach Blvd, Redondo Beach, CA 90278", "url": "https://wheremusicmeetsthesoul.com/"},
        "the-wallis": {"name": "The Wallis", "neighborhood": "Beverly Hills", "address": "9390 N Santa Monica Blvd, Beverly Hills, CA 90210", "url": "https://thewallis.org/"},
        "hudson-theatres": {"name": "Hudson Theatres", "neighborhood": "Hollywood", "address": "6539 Santa Monica Blvd, Los Angeles, CA 90038", "lat": 34.0909, "lon": -118.3323, "url": "https://www.hudsontheatre.com/"},
        "whitefire-theatre": {"name": "Whitefire Theatre", "neighborhood": "Sherman Oaks", "address": "13500 Ventura Blvd, Sherman Oaks, CA 91423", "url": "https://whitefire.stagey.net/"},
        "a-noise-within": {"name": "A Noise Within", "neighborhood": "Pasadena", "address": "3352 E Foothill Blvd, Pasadena, CA 91107", "url": "https://www.anoisewithin.org/"},
        "catalina-jazz-club": {"name": "Catalina Jazz Club", "neighborhood": "Hollywood", "address": "6725 Sunset Blvd, Los Angeles, CA 90028", "url": "https://catalinajazzclub.com/"},
        "sam-first": {"name": "Sam First", "neighborhood": "Westchester", "address": "6171 W Century Blvd, Los Angeles, CA 90045", "url": "https://www.samfirstbar.com/"},
        "colburn-school": {"name": "Colburn School", "neighborhood": "Downtown", "address": "200 S Grand Ave, Los Angeles, CA 90012", "url": "https://colburnschool.edu/calendar/"},
        "dorothy-chandler-pavilion": {"name": "Dorothy Chandler Pavilion", "neighborhood": "Downtown", "address": "135 N Grand Ave, Los Angeles, CA 90012", "url": "https://www.laopera.org/"},
        "geffen-playhouse": {"name": "Geffen Playhouse", "neighborhood": "Westwood", "address": "10886 Le Conte Ave, Los Angeles, CA 90024", "url": "https://www.geffenplayhouse.org/"},
        "royce-hall": {"name": "Royce Hall", "neighborhood": "Westwood", "address": "340 Royce Dr, Los Angeles, CA 90095", "url": "https://cap.ucla.edu/"},
        "the-nimoy": {"name": "The Nimoy", "neighborhood": "Westwood", "address": "1262 Westwood Blvd, Los Angeles, CA 90024", "url": "https://cap.ucla.edu/"},
        "freud-playhouse": {"name": "Freud Playhouse", "neighborhood": "Westwood", "address": "245 Charles E Young Dr E, Los Angeles, CA 90095", "url": "https://cap.ucla.edu/"},
        "los-angeles-ballet-center": {"name": "Los Angeles Ballet Center", "neighborhood": "West LA", "url": "https://www.losangelesballet.org/"},
        "los-angeles-theatre-center": {"name": "Los Angeles Theatre Center", "neighborhood": "Downtown", "address": "514 S Spring St, Los Angeles, CA 90013", "url": "https://www.latinotheaterco.org/"},
        "laugh-factory-hollywood": {"name": "Laugh Factory", "neighborhood": "West Hollywood", "address": "8001 W Sunset Blvd, Los Angeles, CA 90046", "url": "https://www.laughfactory.com/hollywood"},
        "vidiots": {"name": "Vidiots", "neighborhood": "Eagle Rock", "address": "4884 Eagle Rock Blvd, Los Angeles, CA 90041", "url": "https://vidiotsfoundation.org/"},
        "the-frida-cinema": {"name": "The Frida Cinema", "neighborhood": "Santa Ana", "address": "305 E 4th St, Santa Ana, CA 92701", "url": "https://thefridacinema.org/"},
        "alamo-drafthouse-dtla": {"name": "Alamo Drafthouse DTLA", "neighborhood": "Downtown", "address": "700 W 7th St, Los Angeles, CA 90017", "url": "https://drafthouse.com/los-angeles"},
        "new-beverly-cinema": {"name": "New Beverly Cinema", "neighborhood": "Fairfax", "address": "7165 Beverly Blvd, Los Angeles, CA 90036", "url": "https://thenewbev.com/schedule/"},
        "los-feliz-3": {"name": "Los Feliz 3", "neighborhood": "Los Feliz", "address": "1822 N Vermont Ave, Los Angeles, CA 90027", "url": "https://www.americancinematheque.com/"},
        "aero-theatre": {"name": "Aero Theatre", "neighborhood": "Santa Monica", "address": "1328 Montana Ave, Santa Monica, CA 90403", "url": "https://www.americancinematheque.com/"},
        "egyptian-theatre": {"name": "Egyptian Theatre", "neighborhood": "Hollywood", "address": "6712 Hollywood Blvd, Los Angeles, CA 90028", "url": "https://www.americancinematheque.com/"},
        "pantages-theatre": {"name": "Hollywood Pantages", "neighborhood": "Hollywood", "address": "6233 Hollywood Blvd, Los Angeles, CA 90028", "url": "https://www.broadwayinhollywood.com/"},
        "pasadena-playhouse": {"name": "Pasadena Playhouse", "neighborhood": "Pasadena", "address": "39 S El Molino Ave, Pasadena, CA 91101", "url": "https://www.pasadenaplayhouse.org/"},
        "hollywood-bowl": {"name": "Hollywood Bowl", "neighborhood": "Hollywood Hills", "address": "2301 N Highland Ave, Los Angeles, CA 90068", "lat": 34.1122, "lon": -118.3391, "url": "https://www.hollywoodbowl.com/"},
        "the-ford": {"name": "The Ford", "neighborhood": "Cahuenga Pass", "address": "2580 Cahuenga Blvd E, Los Angeles, CA 90068", "url": "https://www.theford.com/"},
        "walt-disney-concert-hall": {"name": "Walt Disney Concert Hall", "neighborhood": "Downtown", "address": "111 S Grand Ave, Los Angeles, CA 90012", "lat": 34.0553, "lon": -118.2498, "url": "https://www.laphil.com/"},
        "troubadour": {"name": "Troubadour", "neighborhood": "West Hollywood", "address": "9081 Santa Monica Blvd, West Hollywood, CA 90069", "lat": 34.0815, "lon": -118.3895, "url": "https://www.troubadour.com/"},
        "non-plus-ultra": {"name": "Non Plus Ultra", "neighborhood": "Address by DM", "url": "https://www.eventbrite.com/o/npu-16532911902"},
        "the-smell": {"name": "The Smell", "neighborhood": "Downtown", "address": "247 S Main St, Los Angeles, CA 90012", "lat": 34.0512, "lon": -118.2470, "url": "https://www.thesmell.org/events"},
        "the-echo": {"name": "The Echo", "neighborhood": "Echo Park", "address": "1822 W Sunset Blvd, Los Angeles, CA 90026", "lat": 34.0779, "lon": -118.2601, "url": "https://www.theecho.com/shows/rooms/the-echo"},
        "the-wiltern": {"name": "The Wiltern", "neighborhood": "Koreatown", "address": "3790 Wilshire Blvd, Los Angeles, CA 90010", "lat": 34.0617, "lon": -118.3085, "url": "https://www.wiltern.com/shows"},
        "hollywood-palladium": {"name": "Hollywood Palladium", "neighborhood": "Hollywood", "address": "6215 W Sunset Blvd, Los Angeles, CA 90028", "lat": 34.0979, "lon": -118.3247, "url": "https://www.hollywoodpalladium.com/shows"},
        "greek-theatre": {"name": "Greek Theatre", "neighborhood": "Griffith Park", "address": "2700 N Vermont Ave, Los Angeles, CA 90027", "lat": 34.1197, "lon": -118.2966, "url": "https://www.lagreektheatre.com/"},
        "el-rey-theatre": {"name": "El Rey Theatre", "neighborhood": "Mid-Wilshire", "lat": 34.0618, "lon": -118.3502},
        "fonda-theatre": {"name": "Fonda Theatre", "neighborhood": "Hollywood", "lat": 34.1019, "lon": -118.3231},
        "the-novo": {"name": "The Novo", "neighborhood": "Downtown", "lat": 34.0449, "lon": -118.2664},
        "the-roxy": {"name": "The Roxy", "neighborhood": "West Hollywood", "lat": 34.0903, "lon": -118.3885},
        "shrine-expo-hall": {"name": "Shrine Expo Hall", "neighborhood": "University Park", "lat": 34.0235, "lon": -118.2813},
        "shrine-auditorium": {"name": "Shrine Auditorium", "neighborhood": "University Park", "lat": 34.0235, "lon": -118.2813},
        "teragram-ballroom": {"name": "Teragram Ballroom", "neighborhood": "Westlake", "address": "1234 W 7th St, Los Angeles, CA 90017", "lat": 34.0517, "lon": -118.2664, "url": "https://teragramballroom.com/calendar/"},
        "whisky-a-go-go": {"name": "Whisky a Go Go", "neighborhood": "West Hollywood", "address": "8901 W Sunset Blvd, West Hollywood, CA 90069", "lat": 34.0908, "lon": -118.3856, "url": "https://www.whiskyagogo.com/"},
        "lodge-room": {"name": "Lodge Room", "neighborhood": "Highland Park", "address": "104 N Avenue 56, Los Angeles, CA 90042", "lat": 34.1105, "lon": -118.1916, "url": "https://www.lodgeroomhlp.com/"},
        "1720": {"name": "1720", "neighborhood": "Arts District", "address": "1720 E 16th St, Los Angeles, CA 90021", "lat": 34.0197, "lon": -118.2378, "url": "https://1720.la/"},
        "the-mint": {"name": "The Mint", "neighborhood": "Mid-City", "address": "6010 W Pico Blvd, Los Angeles, CA 90035", "lat": 34.0543, "lon": -118.3690, "url": "https://themintla.com/"},
        "permanent-records-roadhouse": {"name": "Permanent Records Roadhouse", "neighborhood": "Cypress Park", "address": "1906 Cypress Ave, Los Angeles, CA 90065", "url": "http://roadhouse.permanentrecordsla.com/"},
    },
}

# San Francisco down through the Peninsula and South Bay to Santa Cruz.
BAY_AREA_CITIES = [
    "San Francisco", "Oakland", "Berkeley", "Emeryville", "Richmond", "Alameda", "Concord", "Walnut Creek",
    "San Mateo", "Redwood City", "Palo Alto", "Menlo Park", "Mountain View", "Sunnyvale", "Santa Clara",
    "San Jose", "Saratoga", "Los Gatos", "Campbell", "Santa Cruz", "Felton", "Capitola", "Soquel", "Aptos",
]

BAY_AREA = {
    "id": "bay-area",
    "name": "San Francisco",
    "timezone": "America/Los_Angeles",
    "ready": True,
    "sources": [
        # Music: San Francisco
        {"adapter": "ticketweb_plugin", "url": "https://www.theindependentsf.com/", "venue": "the-independent"},
        {"adapter": "ticketweb_plugin", "url": "https://www.augusthallsf.com/", "venue": "august-hall"},
        {"adapter": "ticketweb_plugin", "url": "https://www.neckofthewoodssf.com/", "venue": "neck-of-the-woods"},
        {"adapter": "ticketweb_plugin", "url": "https://www.brickandmortarmusic.com/", "venue": "brick-mortar-music-hall"},
        {"adapter": "seetickets_list", "url": "https://thechapelsf.com/music/", "venue": "the-chapel"},
        {"adapter": "seetickets_list", "url": "https://www.hotelutah.com/", "venue": "hotel-utah"},
        {"adapter": "rockhouse", "url": "https://boomboomroom.com/", "venue": "boom-boom-room"},
        {
            # Redesigned Dec 2026: bill cards with a datetime and a room tag.
            "adapter": "dated_cards", "url": "https://cafedunord.com/", "venue": "cafe-du-nord",
            "card": r'<li class="bill-card ', "title": "poster-name bill-card__name",
            "rooms": {"Cafe du Nord": "cafe-du-nord", "Café du Nord": "cafe-du-nord", "Swedish American Hall": "swedish-american-hall"},
        },
        {"adapter": "dated_cards", "url": "https://www.thecastro.com/", "venue": "the-castro", "card": r"wp-block-post-featured-image", "title": "show-title"},
        # Music: East Bay, Marin and the South Bay
        {"adapter": "seetickets_list", "url": "https://www.theestorkclub.com/", "venue": "thee-stork-club"},
        {"adapter": "webflow_shows", "url": "https://www.theuctheatre.org/events", "venue": "uc-theatre", "card": "shows-collection-item"},
        {"adapter": "webflow_shows", "url": "https://www.cornerstoneberkeley.com/", "venue": "cornerstone", "card": 'class="event-card', "title": "main-title-hover"},
        {"adapter": "yoshis", "url": "https://yoshis.com/", "venue": "yoshis"},
        {"adapter": "rockhouse", "url": "https://www.sweetwatermusichall.com/", "venue": "sweetwater-music-hall"},
        {"adapter": "venuepilot", "accounts": [992], "venue": "ivy-room", "site": "https://www.ivyroom.com/", "url": "https://www.ivyroom.com/"},
        {"adapter": "live_nation", "url": "https://montalvoarts.org/", "venue": "montalvo-arts-center"},
        # Santa Cruz
        {"adapter": "rockhouse", "url": "https://www.catalystclub.com/", "venue": "the-catalyst"},
        {"adapter": "ticketweb_plugin", "url": "https://www.moesalley.com/", "venue": "moes-alley"},
        {"adapter": "tribe_events", "url": "https://kuumbwajazz.org", "venue": "kuumbwa-jazz", "name": "Kuumbwa Jazz"},
        # Comedy
        {"adapter": "improv", "url": "https://improv.com/sanjose/calendar/", "venue": "san-jose-improv", "category": "comedy"},
        {"adapter": "seatengine", "url": "https://rooster-t-feathers.seatengine-sites.com/events", "venue": "rooster-t-feathers", "category": "comedy"},
        # Film
        {"adapter": "roxie", "url": "https://roxie.com/calendar/", "venue": "roxie-theater", "category": "film"},
        {"adapter": "bampfa", "url": "https://bampfa.org/visit/calendar", "venue": "bampfa"},
        {"adapter": "tribe_events", "url": "https://www.artiststelevisionaccess.org", "venue": "artists-television-access", "name": "Artists' Television Access", "category": "film"},
        {
            "adapter": "alamo", "label": "alamo bay area", "category": "film",
            "url": "https://drafthouse.com/s/mother/v2/schedule/market/sf", "site": "https://drafthouse.com/sf",
            "cinemas": {"San Francisco": "alamo-new-mission", "Mountain View": "alamo-mountain-view", "Valley Fair": "alamo-valley-fair"},
        },
        # Theater
        {"adapter": "squarespace_events", "url": "https://www.magictheatre.org/calendar", "venue": "magic-theatre", "category": "theater"},
        # Nightlife and DICE rooms
        {
            "adapter": "dice_venues", "label": "dice.fm venues", "url": "https://dice.fm/venue/",
            "venues": ["the-knockout-3neg", "kilowatt-v9v6", "bottom-of-the-hill-dk9eo", "the-lab-bogk"],
        },
        {
            "adapter": "dice_venues", "label": "dice.fm clubs", "url": "https://dice.fm/venue/", "category": "party",
            "venues": ["halcyon-sf-mabv", "cat-club-l88vl"],
        },
        # Region-wide
        {
            "adapter": "aeg",
            "url": "https://aegwebprod.blob.core.windows.net/json/events/19/events.json",
            "cities": BAY_AREA_CITIES,
        },
        {
            "adapter": "dice_city",
            "label": "dice.fm city",
            "url": "https://dice.fm/browse/sanfrancisco-60dee10ce5e339918757f0db",
            "categories": DICE_CATEGORIES,
        },
        {
            "adapter": "ticketmaster",
            "url": "https://app.ticketmaster.com/discovery/v2/events.json",
            "dma": 382,
            "cities": BAY_AREA_CITIES,
        },
    ],
    "venues": {
        "the-fillmore": {"name": "The Fillmore", "neighborhood": "Western Addition", "address": "1805 Geary Blvd, San Francisco, CA 94115", "url": "https://www.thefillmore.com/shows"},
        "the-masonic": {"name": "The Masonic", "neighborhood": "Nob Hill", "address": "1111 California St, San Francisco, CA 94108", "url": "https://sfmasonic.com/"},
        "the-independent": {"name": "The Independent", "neighborhood": "NoPa", "address": "628 Divisadero St, San Francisco, CA 94117", "url": "https://www.theindependentsf.com/"},
        "august-hall": {"name": "August Hall", "neighborhood": "Union Square", "address": "420 Mason St, San Francisco, CA 94102", "url": "https://www.augusthallsf.com/"},
        "neck-of-the-woods": {"name": "Neck of the Woods", "neighborhood": "Inner Richmond", "address": "406 Clement St, San Francisco, CA 94118", "url": "https://www.neckofthewoodssf.com/"},
        "brick-mortar-music-hall": {"name": "Brick & Mortar Music Hall", "neighborhood": "Mission", "address": "1710 Mission St, San Francisco, CA 94103", "url": "https://www.brickandmortarmusic.com/"},
        "the-chapel": {"name": "The Chapel", "neighborhood": "Mission", "address": "777 Valencia St, San Francisco, CA 94110", "url": "https://thechapelsf.com/music/"},
        "hotel-utah": {"name": "Hotel Utah Saloon", "neighborhood": "SoMa", "address": "500 4th St, San Francisco, CA 94107", "url": "https://www.hotelutah.com/"},
        "boom-boom-room": {"name": "Boom Boom Room", "neighborhood": "Fillmore", "address": "1601 Fillmore St, San Francisco, CA 94115", "url": "https://boomboomroom.com/"},
        "cafe-du-nord": {"name": "Cafe du Nord", "neighborhood": "Castro", "address": "2174 Market St, San Francisco, CA 94114", "url": "https://www.cafedunord.com/"},
        "swedish-american-hall": {"name": "Swedish American Hall", "neighborhood": "Castro", "address": "2174 Market St, San Francisco, CA 94114", "url": "https://www.cafedunord.com/"},
        "the-castro": {"name": "The Castro Theatre", "neighborhood": "Castro", "address": "429 Castro St, San Francisco, CA 94114", "url": "https://www.thecastro.com/"},
        "thee-stork-club": {"name": "Thee Stork Club", "neighborhood": "Oakland", "address": "2330 Telegraph Ave, Oakland, CA 94612", "url": "https://www.theestorkclub.com/"},
        "uc-theatre": {"name": "The UC Theatre", "neighborhood": "Berkeley", "address": "2036 University Ave, Berkeley, CA 94704", "url": "https://www.theuctheatre.org/"},
        "cornerstone": {"name": "Cornerstone", "neighborhood": "Berkeley", "address": "2367 Shattuck Ave, Berkeley, CA 94704", "url": "https://www.cornerstoneberkeley.com/"},
        "yoshis": {"name": "Yoshi's", "neighborhood": "Oakland", "address": "510 Embarcadero W, Oakland, CA 94607", "url": "https://yoshis.com/"},
        "sweetwater-music-hall": {"name": "Sweetwater Music Hall", "neighborhood": "Mill Valley", "address": "19 Corte Madera Ave, Mill Valley, CA 94941", "url": "https://sweetwatermusichall.org/"},
        "the-catalyst": {"name": "The Catalyst", "neighborhood": "Santa Cruz", "address": "1011 Pacific Ave, Santa Cruz, CA 95060", "url": "https://www.catalystclub.com/"},
        "moes-alley": {"name": "Moe's Alley", "neighborhood": "Santa Cruz", "address": "1535 Commercial Way, Santa Cruz, CA 95065", "url": "https://www.moesalley.com/"},
        "kuumbwa-jazz": {"name": "Kuumbwa Jazz Center", "neighborhood": "Santa Cruz", "address": "320 Cedar St, Santa Cruz, CA 95060", "url": "https://kuumbwajazz.org/"},
        "cobbs-comedy-club": {"name": "Cobb's Comedy Club", "neighborhood": "North Beach", "address": "915 Columbus Ave, San Francisco, CA 94133", "url": "https://www.cobbscomedy.com/"},
        "punch-line": {"name": "Punch Line", "neighborhood": "Financial District", "address": "444 Battery St, San Francisco, CA 94111", "url": "https://www.punchlinecomedyclub.com/"},
        "san-jose-improv": {"name": "San Jose Improv", "neighborhood": "San Jose", "address": "62 S 2nd St, San Jose, CA 95113", "url": "https://improv.com/sanjose/"},
        "roxie-theater": {"name": "Roxie Theater", "neighborhood": "Mission", "address": "3117 16th St, San Francisco, CA 94103", "url": "https://roxie.com/"},
        "bampfa": {"name": "BAMPFA", "neighborhood": "Berkeley", "address": "2155 Center St, Berkeley, CA 94704", "url": "https://bampfa.org/"},
        "artists-television-access": {"name": "Artists' Television Access", "neighborhood": "Mission", "address": "992 Valencia St, San Francisco, CA 94110", "url": "https://www.atasite.org/"},
        "alamo-new-mission": {"name": "Alamo Drafthouse New Mission", "neighborhood": "Mission", "address": "2550 Mission St, San Francisco, CA 94110", "url": "https://drafthouse.com/sf"},
        "alamo-mountain-view": {"name": "Alamo Drafthouse Mountain View", "neighborhood": "Mountain View", "address": "2306 Charleston Rd, Mountain View, CA 94043", "url": "https://drafthouse.com/sf"},
        "alamo-valley-fair": {"name": "Alamo Drafthouse Valley Fair", "neighborhood": "San Jose", "address": "2855 Stevens Creek Blvd, Santa Clara, CA 95050", "url": "https://drafthouse.com/sf"},
        "ivy-room": {"name": "Ivy Room", "neighborhood": "Albany", "address": "860 San Pablo Ave, Albany, CA 94706", "url": "https://www.ivyroom.com/"},
        "montalvo-arts-center": {"name": "Montalvo Arts Center", "neighborhood": "Saratoga", "address": "15400 Montalvo Rd, Saratoga, CA 95070", "url": "https://montalvoarts.org/"},
        "rooster-t-feathers": {"name": "Rooster T. Feathers", "neighborhood": "Sunnyvale", "address": "157 W El Camino Real, Sunnyvale, CA 94087", "url": "https://www.roostertfeathers.com/"},
        "magic-theatre": {"name": "Magic Theatre", "neighborhood": "Fort Mason", "address": "2 Marina Blvd, San Francisco, CA 94123", "url": "https://www.magictheatre.org/"},
    },
}

SAN_DIEGO_CITIES = ["San Diego", "Solana Beach", "Del Mar", "Chula Vista", "Escondido", "Oceanside", "La Jolla", "Carlsbad", "Encinitas", "La Mesa", "El Cajon", "Coronado"]

SAN_DIEGO = {
    "id": "san-diego",
    "name": "San Diego",
    "timezone": "America/Los_Angeles",
    "ready": True,
    "sources": [
        # Music
        {"adapter": "ticketweb_index", "url": "https://bellyup.com/events/", "venue": "belly-up-tavern"},
        {"adapter": "tribe_events", "url": "https://www.theholdingcompanyob.com", "venue": "the-holding-company", "name": "The Holding Company"},
        {"adapter": "tribe_events", "url": "https://www.whistlestopbar.com", "venue": "whistle-stop", "name": "Whistle Stop"},
        # Comedy
        {"adapter": "seatengine", "url": "https://www.micdropcomedysandiego.com/events", "venue": "mic-drop-comedy", "category": "comedy", "skip": "open mic|comedy class"},
        {"adapter": "live_nation", "url": "https://www.madhousecomedyclub.com/", "venue": "mad-house-comedy", "category": "comedy"},
        # Film
        {"adapter": "nightjar_cinema", "url": "https://digitalgym.org/coming-soon/", "venue": "digital-gym-cinema", "category": "film"},
        # Nightlife
        {"adapter": "club_events", "url": "https://www.novasd.com/events/", "venue": "nova-sd", "category": "party"},
        # Region-wide
        {
            "adapter": "aeg",
            "url": "https://aegwebprod.blob.core.windows.net/json/events/19/events.json",
            "cities": SAN_DIEGO_CITIES,
        },
        {
            "adapter": "ticketmaster",
            "url": "https://app.ticketmaster.com/discovery/v2/events.json",
            "dma": 381,
            "cities": SAN_DIEGO_CITIES,
        },
    ],
    "venues": {
        "observatory-north-park": {"name": "Observatory North Park", "neighborhood": "North Park", "address": "2891 University Ave, San Diego, CA 92104", "url": "https://www.observatorysd.com/shows"},
        "house-of-blues-san-diego": {"name": "House of Blues San Diego", "neighborhood": "Gaslamp", "address": "1055 5th Ave, San Diego, CA 92101", "url": "https://www.houseofblues.com/sandiego"},
        "belly-up-tavern": {"name": "Belly Up Tavern", "neighborhood": "Solana Beach", "address": "143 S Cedros Ave, Solana Beach, CA 92075", "url": "https://bellyup.com/"},
        "the-holding-company": {"name": "The Holding Company", "neighborhood": "Ocean Beach", "address": "5046 Newport Ave, San Diego, CA 92107", "url": "https://www.theholdingcompanyob.com/"},
        "whistle-stop": {"name": "Whistle Stop", "neighborhood": "South Park", "address": "2236 Fern St, San Diego, CA 92104", "url": "https://www.whistlestopbar.com/"},
        "mic-drop-comedy": {"name": "Mic Drop Comedy", "neighborhood": "Kearny Mesa", "address": "8878 Clairemont Mesa Blvd, San Diego, CA 92123", "url": "https://www.micdropcomedysandiego.com/"},
        "mad-house-comedy": {"name": "Mad House Comedy Club", "neighborhood": "Gaslamp", "address": "801 Fourth Ave, San Diego, CA 92101", "url": "https://www.madhousecomedyclub.com/"},
        "digital-gym-cinema": {"name": "Digital Gym Cinema", "neighborhood": "East Village", "address": "1100 Market St, San Diego, CA 92101", "url": "https://digitalgym.org/"},
        "nova-sd": {"name": "Nova SD", "neighborhood": "Gaslamp", "address": "454 6th Ave, San Diego, CA 92101", "url": "https://www.novasd.com/"},
    },
}

# --- Regions added November 2026 -------------------------------------------
# "second_run" regions are refreshed by their own workflow (refresh-more.yml), staggered
# from the main one, so neither run outgrows GitHub's time limit. Each starts from the
# region-wide feeds (Ticketmaster, AEG, DICE) plus film and comedy where a reader exists;
# individual venues get added over time.



def aeg_feeds(numbers, cities):
    return [{"adapter": "aeg", "label": "aeg feed %d" % n, "url": "https://aegwebprod.blob.core.windows.net/json/events/%d/events.json" % n, "cities": cities}
            for n in numbers]


SEATTLE_CITIES = ["Seattle", "Tacoma", "Bellevue", "Redmond", "Kirkland", "Everett", "Woodinville", "Auburn", "Renton",
                  "Bothell", "Shoreline", "Kent", "Tukwila", "Issaquah", "Snoqualmie"]
SEATTLE = {
    "id": "seattle", "name": "Seattle", "timezone": "America/Los_Angeles", "ready": True, "second_run": True,
    "sources": [
        {"adapter": "dice_city", "label": "dice.fm city", "url": "https://dice.fm/browse/seattle-5e3c245c136e51081e406ed1", "categories": DICE_CATEGORIES},
        *aeg_feeds([23], SEATTLE_CITIES),
        {"adapter": "ticketmaster", "url": TICKETMASTER_URL, "dma": 385, "cities": SEATTLE_CITIES},
    ],
    "venues": {},
}

PORTLAND_CITIES = ["Portland", "Beaverton", "Hillsboro", "Gresham", "Lake Oswego", "Tigard", "Vancouver", "Milwaukie",
                   "Troutdale", "Ridgefield", "Oregon City", "Tualatin"]
PORTLAND = {
    "id": "portland", "name": "Portland", "timezone": "America/Los_Angeles", "ready": True, "second_run": True,
    "sources": [
        {"adapter": "dice_venues", "label": "dice.fm venues", "url": "https://dice.fm/venue/", "venues": ["swan-dive-k6xx8"]},
        *aeg_feeds([23], PORTLAND_CITIES),
        {"adapter": "ticketmaster", "url": TICKETMASTER_URL, "cities": PORTLAND_CITIES,
         "places": [("Portland", "OR"), ("Beaverton", "OR"), ("Hillsboro", "OR"), ("Vancouver", "WA")]},
    ],
    "venues": {},
}

LAS_VEGAS_CITIES = ["Las Vegas", "Henderson", "North Las Vegas", "Paradise", "Spring Valley", "Summerlin", "Boulder City"]
LAS_VEGAS = {
    "id": "las-vegas", "name": "Las Vegas", "timezone": "America/Los_Angeles", "ready": True, "second_run": True,
    "sources": [
        {"adapter": "dice_city", "label": "dice.fm city", "url": "https://dice.fm/browse/lasvegas-5e3c232c136e51081e406ece", "categories": DICE_CATEGORIES},
        {"adapter": "ticketmaster", "url": TICKETMASTER_URL, "dma": 319, "cities": LAS_VEGAS_CITIES},
    ],
    "venues": {},
}

DENVER_CITIES = ["Denver", "Englewood", "Aurora", "Lakewood", "Boulder", "Morrison", "Broomfield", "Littleton", "Westminster",
                 "Golden", "Commerce City", "Greenwood Village", "Arvada", "Wheat Ridge", "Louisville", "Fort Collins"]
DENVER = {
    "id": "denver", "name": "Denver", "timezone": "America/Denver", "ready": True, "second_run": True,
    "sources": [
        {"adapter": "dice_venues", "label": "dice.fm venues", "url": "https://dice.fm/venue/",
         "venues": ["hi-dive-8kwv", "skylark-lounge-7x7b", "esp-hi-fi-bbdlo", "1134-broadway-53d2k"]},
        *aeg_feeds([2, 7, 37, 44, 89], DENVER_CITIES),
        {"adapter": "improv", "url": "https://improv.com/denver/calendar/", "venue": "denver-improv", "category": "comedy"},
        {
            "adapter": "alamo", "label": "alamo denver", "category": "film",
            "url": "https://drafthouse.com/s/mother/v2/schedule/market/denver", "site": "https://drafthouse.com/denver",
            "cinemas": {"Sloans Lake": "alamo-sloans-lake", "Westminster": "alamo-westminster", "Littleton": "alamo-littleton"},
        },
        {"adapter": "ticketmaster", "url": TICKETMASTER_URL, "dma": 264, "cities": DENVER_CITIES},
    ],
    "venues": {
        "denver-improv": {"name": "Denver Improv", "neighborhood": "Central Park", "address": "8246 Northfield Blvd, Denver, CO 80238", "url": "https://improv.com/denver/"},
        "alamo-sloans-lake": {"name": "Alamo Drafthouse Sloans Lake", "neighborhood": "Sloan's Lake", "address": "4255 W Colfax Ave, Denver, CO 80204", "url": "https://drafthouse.com/denver"},
        "alamo-westminster": {"name": "Alamo Drafthouse Westminster", "neighborhood": "Westminster", "address": "8905 Westminster Blvd, Westminster, CO 80031", "url": "https://drafthouse.com/denver"},
        "alamo-littleton": {"name": "Alamo Drafthouse Littleton", "neighborhood": "Littleton", "address": "7301 S Santa Fe Dr, Littleton, CO 80120", "url": "https://drafthouse.com/denver"},
    },
}

AUSTIN_CITIES = ["Austin", "Round Rock", "Del Valle", "Cedar Park", "Pflugerville", "Dripping Springs", "Georgetown",
                 "San Marcos", "Buda", "Spicewood", "Bee Cave", "Lakeway"]
AUSTIN = {
    "id": "austin", "name": "Austin", "timezone": "America/Chicago", "ready": True, "second_run": True,
    "sources": [
        # Venues' own calendars (found via Visit Austin's venue guides)
        {"adapter": "live_nation", "url": "https://thesaxonpub.com/", "venue": "saxon-pub"},
        {"adapter": "live_nation", "url": "https://donnsdepot.com/", "venue": "donns-depot"},
        {"adapter": "tribe_events", "url": "https://flamingocantina.com", "venue": "flamingo-cantina", "name": "Flamingo Cantina"},
        {"adapter": "ical_feed", "label": "little longhorn saloon",
         "url": "https://calendar.google.com/calendar/ical/littlelonghorncalendar%40gmail.com/public/basic.ics", "venue": "little-longhorn-saloon", "skip": "^(pending|tba|tbd)$"},
        {"adapter": "live_nation", "url": "https://eastaustincomedy.com/", "venue": "east-austin-comedy-club", "category": "comedy"},
        {"adapter": "live_nation", "url": "https://the-velveeta-room-the-velveeta-room.seatengine.com/calendar", "venue": "velveeta-room", "category": "comedy"},
        {"adapter": "tribe_events", "url": "https://thecontemporaryaustin.org", "venue": "the-contemporary-austin", "name": "The Contemporary Austin", "category": "museum"},
        {"adapter": "tnew", "url": "https://tickets.austintheatre.org", "venue": "paramount-stateside", "product_types": {"5": "film"}},
        {"adapter": "bandzoogle", "url": "https://elephantroom.com/calendar", "venue": "elephant-room", "category": "music"},
        {"adapter": "turntable", "url": "https://parker-jazz.turntabletickets.com/", "venue": "parker-jazz-club", "category": "music"},
        {"adapter": "creek_calendar", "url": "https://thecreekandthecave.com/calendar", "venue": "creek-and-the-cave", "category": "comedy"},
        {"adapter": "ticketsauce", "url": "https://vulcanatx.ticketsauce.com/", "venue": "vulcan-gas-company"},
        {"adapter": "dice_city", "label": "dice.fm city", "url": "https://dice.fm/browse/austin-5e3c24db136e51081e406ed3", "categories": DICE_CATEGORIES},
        {
            "adapter": "alamo", "label": "alamo austin", "category": "film",
            "url": "https://drafthouse.com/s/mother/v2/schedule/market/austin", "site": "https://drafthouse.com/austin",
            "cinemas": {"Village": "alamo-village", "Slaughter Lane": "alamo-slaughter-lane", "South Lamar": "alamo-south-lamar",
                        "Lakeline": "alamo-lakeline", "Mueller": "alamo-mueller"},
        },
        {"adapter": "ticketmaster", "url": TICKETMASTER_URL, "dma": 222, "cities": AUSTIN_CITIES},
    ],
    "venues": {
        "saxon-pub": {"name": "The Saxon Pub", "neighborhood": "South Lamar", "address": "1320 S Lamar Blvd, Austin, TX 78704", "url": "https://thesaxonpub.com/"},
        "donns-depot": {"name": "Donn's Depot", "neighborhood": "Clarksville", "address": "1600 W 5th St, Austin, TX 78703", "url": "https://donnsdepot.com/"},
        "flamingo-cantina": {"name": "Flamingo Cantina", "neighborhood": "6th Street", "address": "515 E 6th St, Austin, TX 78701", "url": "https://flamingocantina.com/"},
        "little-longhorn-saloon": {"name": "Little Longhorn Saloon", "neighborhood": "Burnet Road", "address": "5434 Burnet Rd, Austin, TX 78756", "url": "https://www.thelittlelonghornsaloon.com/"},
        "east-austin-comedy-club": {"name": "East Austin Comedy Club", "neighborhood": "East Austin", "address": "2505 E 6th St Suite D, Austin, TX 78702", "url": "https://eastaustincomedy.com/"},
        "velveeta-room": {"name": "The Velveeta Room", "neighborhood": "6th Street", "address": "521 E 6th St, Austin, TX 78701", "url": "https://thevelveetaroom.com/"},
        "paramount-stateside": {"name": "Paramount & Stateside Theatres", "neighborhood": "Congress Avenue", "address": "713 Congress Ave, Austin, TX 78701", "url": "https://austintheatre.org/"},
        "elephant-room": {"name": "Elephant Room", "neighborhood": "Congress Avenue", "address": "315 Congress Ave, Austin, TX 78701", "url": "https://elephantroom.com/"},
        "parker-jazz-club": {"name": "Parker Jazz Club", "neighborhood": "Warehouse District", "address": "117 W 4th St, Austin, TX 78701", "url": "https://parkerjazzclub.com/"},
        "creek-and-the-cave": {"name": "The Creek and The Cave", "neighborhood": "East 7th Street", "address": "611 E 7th St, Austin, TX 78701", "url": "https://creekandcave.com/"},
        "vulcan-gas-company": {"name": "Vulcan Gas Company", "neighborhood": "6th Street", "address": "418 E 6th St, Austin, TX 78701", "url": "https://vulcanatx.com/"},
        "the-contemporary-austin": {"name": "The Contemporary Austin", "neighborhood": "Downtown", "address": "700 Congress Ave, Austin, TX 78701", "url": "https://thecontemporaryaustin.org/"},
        "alamo-village": {"name": "Alamo Drafthouse Village", "neighborhood": "Allandale", "address": "2700 W Anderson Ln, Austin, TX 78757", "url": "https://drafthouse.com/austin"},
        "alamo-slaughter-lane": {"name": "Alamo Drafthouse Slaughter Lane", "neighborhood": "South Austin", "address": "5701 W Slaughter Ln, Austin, TX 78749", "url": "https://drafthouse.com/austin"},
        "alamo-south-lamar": {"name": "Alamo Drafthouse South Lamar", "neighborhood": "South Lamar", "address": "1120 S Lamar Blvd, Austin, TX 78704", "url": "https://drafthouse.com/austin"},
        "alamo-lakeline": {"name": "Alamo Drafthouse Lakeline", "neighborhood": "Cedar Park", "address": "14028 N US Hwy 183 Bldg F, Austin, TX 78717", "url": "https://drafthouse.com/austin"},
        "alamo-mueller": {"name": "Alamo Drafthouse Mueller", "neighborhood": "Mueller", "address": "1911 Aldrich St, Austin, TX 78723", "url": "https://drafthouse.com/austin"},
    },
}

PHOENIX_CITIES = ["Phoenix", "Tempe", "Scottsdale", "Mesa", "Chandler", "Glendale", "Gilbert", "Peoria", "Avondale",
                  "Goodyear", "Surprise"]
PHOENIX = {
    "id": "phoenix", "name": "Phoenix", "timezone": "America/Phoenix", "ready": True, "second_run": True,
    "sources": [
        {"adapter": "ticketmaster", "url": TICKETMASTER_URL, "dma": 359, "cities": PHOENIX_CITIES},
    ],
    "venues": {},
}

DETROIT_CITIES = ["Detroit", "Royal Oak", "Ferndale", "Hamtramck", "Pontiac", "Ann Arbor", "Clarkston", "Sterling Heights",
                  "Dearborn", "Ypsilanti", "Auburn Hills", "Southfield", "Warren", "Clinton Township", "Rochester Hills", "Windsor"]
DETROIT = {
    "id": "detroit", "name": "Detroit", "timezone": "America/Detroit", "ready": True, "second_run": True,
    "sources": [
        {"adapter": "dice_city", "label": "dice.fm city", "url": "https://dice.fm/browse/detroit-5e3c22d9136e51081e406ecd", "categories": DICE_CATEGORIES},
        *aeg_feeds([40], DETROIT_CITIES),
        {"adapter": "ticketmaster", "url": TICKETMASTER_URL, "dma": 266, "cities": DETROIT_CITIES},
    ],
    "venues": {},
}

NEW_YORK_CITIES = ["New York", "Brooklyn", "Queens", "Long Island City", "Bronx", "Staten Island", "Jersey City", "Hoboken",
                   "Astoria", "Flushing", "Ridgewood", "Forest Hills", "Manhattan"]
NEW_YORK = {
    "id": "new-york", "name": "New York City", "timezone": "America/New_York", "ready": True, "second_run": True,
    "sources": [
        {"adapter": "dice_city", "label": "dice.fm city", "url": "https://dice.fm/browse/new_york-5bbf4db0f06331478e9b2c59", "categories": DICE_CATEGORIES},
        *aeg_feeds([15, 58, 59, 85], NEW_YORK_CITIES),
        {
            "adapter": "alamo", "label": "alamo nyc", "category": "film",
            "url": "https://drafthouse.com/s/mother/v2/schedule/market/nyc", "site": "https://drafthouse.com/nyc",
            "cinemas": {"Lower Manhattan": "alamo-lower-manhattan", "Staten Island": "alamo-staten-island", "Downtown Brooklyn": "alamo-downtown-brooklyn"},
        },
        {"adapter": "ticketmaster", "url": TICKETMASTER_URL, "dma": 345, "cities": NEW_YORK_CITIES, "split_segments": True},
    ],
    "venues": {
        "alamo-lower-manhattan": {"name": "Alamo Drafthouse Lower Manhattan", "neighborhood": "Financial District", "address": "28 Liberty St, New York, NY 10005", "url": "https://drafthouse.com/nyc"},
        "alamo-staten-island": {"name": "Alamo Drafthouse Staten Island", "neighborhood": "Staten Island", "address": "2655 Richmond Ave, Staten Island, NY 10314", "url": "https://drafthouse.com/nyc"},
        "alamo-downtown-brooklyn": {"name": "Alamo Drafthouse Downtown Brooklyn", "neighborhood": "Downtown Brooklyn", "address": "445 Albee Square W, Brooklyn, NY 11201", "url": "https://drafthouse.com/nyc"},
    },
}



# ---------- Cities added Dec 2026: everything within 50 miles of each center ----------
# Refreshed by the third workflow (refresh-new.yml, "group": 3) twice a day. Ticketmaster searches six months
# ahead here (not twelve) to stay inside the key's 5,000 requests a day; big markets search each segment on its
# own so the 1,000-result cap doesn't cut them off. Independent venues are added city by city as they're found.
def new_city(id, name, lat, lon, timezone, area, dice=None, big=False, sources=(), venues=None, group=3, radius=50):
    tm = {"adapter": "ticketmaster", "url": TICKETMASTER_URL, "center": (lat, lon), "radius": radius, "months": 6}
    if big:
        tm["split_segments"] = True
    found = list(sources)
    if dice:
        found.append({"adapter": "dice_city", "label": "dice.fm city", "url": "https://dice.fm/browse/" + dice, "categories": DICE_CATEGORIES})
    return {"id": id, "name": name, "timezone": timezone, "ready": True, "group": group, "area": area, "center": (lat, lon),
            "sources": found + [tm], "venues": venues or {}}


CHICAGO = new_city("chicago", "Chicago", 41.8781, -87.6298, "America/Chicago", "Midwest", dice='chicago-5b238ca66e4bcd93783835b0', big=True)
SALT_LAKE_CITY = new_city("salt-lake-city", "Salt Lake City", 40.7608, -111.891, "America/Denver", "Mountain & Desert", dice=None, big=False)
ST_LOUIS = new_city("st-louis", "St. Louis", 38.627, -90.1994, "America/Chicago", "Midwest", dice=None, big=False)
KANSAS_CITY = new_city("kansas-city", "Kansas City", 39.0997, -94.5786, "America/Chicago", "Midwest", dice=None, big=False)
ATLANTA = new_city("atlanta", "Atlanta", 33.749, -84.388, "America/New_York", "South", dice='atlanta-5d8a48ddb2b23e9f85bd478d', big=True)
NEW_ORLEANS = new_city("new-orleans", "New Orleans", 29.9511, -90.0715, "America/Chicago", "South", dice=None, big=False)
DALLAS = new_city("dallas", "Dallas–Fort Worth", 32.7767, -96.797, "America/Chicago", "Texas & Oklahoma", dice=None, big=True)
HOUSTON = new_city("houston", "Houston", 29.7604, -95.3698, "America/Chicago", "Texas & Oklahoma", dice=None, big=True)
PHILADELPHIA = new_city("philadelphia", "Philadelphia", 39.9526, -75.1652, "America/New_York", "Northeast", dice='philadelphia-60f5b88857fe332ef6268244', big=True)
MINNEAPOLIS = new_city("minneapolis", "Minneapolis–St. Paul", 44.9778, -93.265, "America/Chicago", "Midwest", dice='minneapolis-5e3c2954136e51081e406ed7', big=False)
BOISE = new_city("boise", "Boise", 43.615, -116.2023, "America/Boise", "Mountain & Desert", dice=None, big=False)
WASHINGTON_DC = new_city("washington-dc", "Washington DC", 38.9072, -77.0369, "America/New_York", "Northeast", dice='washingtondc-5e3c290f136e51081e406ed6', big=True)
MIAMI = new_city("miami", "Miami", 25.7617, -80.1918, "America/New_York", "South", dice='miami-5e3bf1b0fe75488ec46cdf9f', big=True)
NASHVILLE = new_city("nashville", "Nashville", 36.1627, -86.7816, "America/Chicago", "South", dice='nashville-5e3c29a8136e51081e406ed8', big=False)
CHARLOTTE = new_city("charlotte", "Charlotte", 35.2271, -80.8431, "America/New_York", "South", dice=None, big=False)
INDIANAPOLIS = new_city("indianapolis", "Indianapolis", 39.7684, -86.1581, "America/Indiana/Indianapolis", "Midwest", dice=None, big=False)
CLEVELAND = new_city("cleveland", "Cleveland", 41.4993, -81.6944, "America/New_York", "Midwest", dice=None, big=False)
BOSTON = new_city("boston", "Boston", 42.3601, -71.0589, "America/New_York", "Northeast", dice=None, big=True)
COLUMBUS = new_city("columbus", "Columbus", 39.9612, -82.9988, "America/New_York", "Midwest", dice=None, big=False)
OKLAHOMA_CITY = new_city("oklahoma-city", "Oklahoma City", 35.4676, -97.5164, "America/Chicago", "Texas & Oklahoma", dice=None, big=False)
BALTIMORE = new_city("baltimore", "Baltimore", 39.2904, -76.6122, "America/New_York", "Northeast", dice=None, big=False)
SAN_ANTONIO = new_city("san-antonio", "San Antonio", 29.4241, -98.4936, "America/Chicago", "Texas & Oklahoma", dice=None, big=False)
PITTSBURGH = new_city("pittsburgh", "Pittsburgh", 40.4406, -79.9959, "America/New_York", "Northeast", dice=None, big=False)
MILWAUKEE = new_city("milwaukee", "Milwaukee", 43.0389, -87.9065, "America/Chicago", "Midwest", dice=None, big=False)
TAMPA_BAY = new_city("tampa-bay", "Tampa Bay", 27.9506, -82.4572, "America/New_York", "South", dice=None, big=False)
ORLANDO = new_city("orlando", "Orlando", 28.5383, -81.3792, "America/New_York", "South", dice=None, big=False)
SACRAMENTO = new_city("sacramento", "Sacramento", 38.5816, -121.4944, "America/Los_Angeles", "West Coast", dice=None, big=False)
RALEIGH_DURHAM = new_city("raleigh-durham", "Raleigh–Durham", 35.8992, -78.8636, "America/New_York", "South", dice=None, big=False)
CINCINNATI = new_city("cincinnati", "Cincinnati", 39.1031, -84.512, "America/New_York", "Midwest", dice=None, big=False)
LOUISVILLE = new_city("louisville", "Louisville", 38.2527, -85.7585, "America/Kentucky/Louisville", "South", dice=None, big=False)
MEMPHIS = new_city("memphis", "Memphis", 35.1495, -90.049, "America/Chicago", "South", dice=None, big=False)
NEW_CITIES = [CHICAGO, SALT_LAKE_CITY, ST_LOUIS, KANSAS_CITY, ATLANTA, NEW_ORLEANS, DALLAS, HOUSTON, PHILADELPHIA, MINNEAPOLIS, BOISE, WASHINGTON_DC, MIAMI, NASHVILLE, CHARLOTTE, INDIANAPOLIS, CLEVELAND, BOSTON, COLUMBUS, OKLAHOMA_CITY, BALTIMORE, SAN_ANTONIO, PITTSBURGH, MILWAUKEE, TAMPA_BAY, ORLANDO, SACRAMENTO, RALEIGH_DURHAM, CINCINNATI, LOUISVILLE, MEMPHIS]

# ---------- Smaller metros added after the first 42 ----------
# Refreshed by the fourth workflow (refresh-small.yml, "group": 4) twice a day. `radius` is 50 miles unless a
# neighbor calls for something else: tighter where a covered city is close (Providence, Toledo, Colorado Springs,
# Greensboro, Asheville, Greenville, Baton Rouge), wider to take in a sister city (Santa Fe, Pensacola, Auburn, Lincoln).
SMALL_CITIES = [
    new_city("honolulu", "Honolulu", 21.3069, -157.8583, "Pacific/Honolulu", "Alaska & Hawaii", group=4),
    new_city("anchorage", "Anchorage", 61.2181, -149.9003, "America/Anchorage", "Alaska & Hawaii", group=4),
    new_city("el-paso", "El Paso", 31.7619, -106.485, "America/Denver", "Texas & Oklahoma", group=4),
    new_city("tulsa", "Tulsa", 36.154, -95.9928, "America/Chicago", "Texas & Oklahoma", group=4),
    new_city("albuquerque", "Albuquerque", 35.0844, -106.6504, "America/Denver", "Mountain & Desert", group=4, radius=60),
    new_city("tucson", "Tucson", 32.2226, -110.9747, "America/Phoenix", "Mountain & Desert", group=4),
    new_city("flagstaff", "Flagstaff", 35.1983, -111.6513, "America/Phoenix", "Mountain & Desert", group=4),
    new_city("colorado-springs", "Colorado Springs", 38.8339, -104.8214, "America/Denver", "Mountain & Desert", group=4, radius=45),
    new_city("reno", "Reno", 39.5296, -119.8138, "America/Los_Angeles", "Mountain & Desert", group=4),
    new_city("spokane", "Spokane", 47.6588, -117.426, "America/Los_Angeles", "West Coast", group=4),
    new_city("madison", "Madison", 43.0731, -89.4012, "America/Chicago", "Midwest", group=4),
    new_city("des-moines", "Des Moines", 41.5868, -93.625, "America/Chicago", "Midwest", group=4),
    new_city("omaha", "Omaha", 41.2565, -95.9345, "America/Chicago", "Midwest", group=4, radius=55),
    new_city("toledo", "Toledo", 41.6528, -83.5379, "America/New_York", "Midwest", group=4, radius=35),
    new_city("fort-wayne", "Fort Wayne", 41.0793, -85.1394, "America/Indiana/Indianapolis", "Midwest", group=4),
    new_city("grand-rapids", "Grand Rapids", 42.9634, -85.6681, "America/Detroit", "Midwest", group=4),
    new_city("wichita", "Wichita", 37.6872, -97.3301, "America/Chicago", "Midwest", group=4),
    new_city("little-rock", "Little Rock", 34.7465, -92.2896, "America/Chicago", "South", group=4),
    new_city("shreveport", "Shreveport", 32.5252, -93.7502, "America/Chicago", "South", group=4),
    new_city("baton-rouge", "Baton Rouge", 30.4515, -91.1871, "America/Chicago", "South", group=4, radius=45),
    new_city("jackson", "Jackson, MS", 32.2988, -90.1848, "America/Chicago", "South", group=4),
    new_city("birmingham", "Birmingham", 33.5186, -86.8104, "America/Chicago", "South", group=4),
    new_city("montgomery", "Montgomery", 32.3792, -86.3077, "America/Chicago", "South", group=4, radius=55),
    new_city("mobile", "Mobile", 30.6954, -88.0399, "America/Chicago", "South", group=4, radius=55),
    new_city("savannah", "Savannah", 32.0809, -81.0912, "America/New_York", "South", group=4),
    new_city("charleston", "Charleston, SC", 32.7765, -79.9311, "America/New_York", "South", group=4),
    new_city("columbia", "Columbia, SC", 34.0007, -81.0348, "America/New_York", "South", group=4),
    new_city("greenville", "Greenville, SC", 34.8526, -82.394, "America/New_York", "South", group=4, radius=45),
    new_city("asheville", "Asheville", 35.5951, -82.5515, "America/New_York", "South", group=4, radius=45),
    new_city("greensboro", "Greensboro–Winston-Salem", 36.0726, -79.792, "America/New_York", "South", group=4, radius=40),
    new_city("knoxville", "Knoxville", 35.9606, -83.9207, "America/New_York", "South", group=4),
    new_city("chattanooga", "Chattanooga", 35.0456, -85.3097, "America/New_York", "South", group=4),
    new_city("lexington", "Lexington", 38.0406, -84.5037, "America/New_York", "South", group=4),
    new_city("richmond", "Richmond", 37.5407, -77.436, "America/New_York", "South", group=4),
    new_city("norfolk", "Norfolk–Virginia Beach", 36.8508, -76.2859, "America/New_York", "South", group=4),
    new_city("tallahassee", "Tallahassee", 30.4383, -84.2807, "America/New_York", "South", group=4),
    new_city("jacksonville", "Jacksonville", 30.3322, -81.6557, "America/New_York", "South", group=4),
    new_city("buffalo", "Buffalo", 42.8864, -78.8784, "America/New_York", "Northeast", group=4),
    new_city("rochester", "Rochester", 43.1566, -77.6088, "America/New_York", "Northeast", group=4),
    new_city("syracuse", "Syracuse", 43.0481, -76.1474, "America/New_York", "Northeast", group=4),
    new_city("albany", "Albany", 42.6526, -73.7562, "America/New_York", "Northeast", group=4),
    new_city("hartford", "Hartford", 41.7658, -72.6734, "America/New_York", "Northeast", group=4),
    new_city("providence", "Providence", 41.824, -71.4128, "America/New_York", "Northeast", group=4, radius=30),
    new_city("portland-me", "Portland, ME", 43.6591, -70.2568, "America/New_York", "Northeast", group=4),
    new_city("burlington", "Burlington", 44.4759, -73.2121, "America/New_York", "Northeast", group=4),
]

# Providence has its own list, so Boston's circle leaves Rhode Island to it. (Foxborough and Mansfield stay in both.)
BOSTON["sources"][-1]["skip_states"] = ["RI"]

# Where the first eleven sit in the app's city picker, and their centers.
for city, area, center in [
    (LOS_ANGELES, "West Coast", (34.0522, -118.2437)), (BAY_AREA, "West Coast", (37.7749, -122.4194)),
    (SAN_DIEGO, "West Coast", (32.7157, -117.1611)), (SEATTLE, "West Coast", (47.6062, -122.3321)),
    (PORTLAND, "West Coast", (45.5152, -122.6784)), (LAS_VEGAS, "Mountain & Desert", (36.1699, -115.1398)),
    (DENVER, "Mountain & Desert", (39.7392, -104.9903)), (AUSTIN, "Texas & Oklahoma", (30.2672, -97.7431)),
    (PHOENIX, "Mountain & Desert", (33.4484, -112.0740)), (DETROIT, "Midwest", (42.3314, -83.0458)),
    (NEW_YORK, "Northeast", (40.7128, -74.0060)),
]:
    city.setdefault("area", area)
    city.setdefault("center", center)

CITIES = [LOS_ANGELES, BAY_AREA, SAN_DIEGO, SEATTLE, PORTLAND, LAS_VEGAS, DENVER, AUSTIN, PHOENIX, DETROIT, NEW_YORK] + NEW_CITIES + SMALL_CITIES


# ---------- Venues found through Bandsintown and Songkick (batches 1 and 2, Dec 2026) ----------
# Each city gets these on top of its regional feeds. Venue names, towns and addresses come from the
# venues' own listings where the feed carries them.
FOUND_VENUES = {
    "los-angeles": [
        ({'adapter': 'seetickets_whitelabel', 'key': 'LargoAtTheCoronet', 'venue': 'largo-at-the-coronet', 'category': 'comedy', 'title_categories': [['watkins|lucius|jazz|linda perry|her band|wainwright|colin hay|steve nieve|love of glen|songs and stories', 'music']]}, {'name': 'Largo at the Coronet', 'neighborhood': 'Beverly Grove', 'address': '366 N La Cienega Blvd, Los Angeles, CA 90048', 'url': 'https://largo-la.com/'}),
        ({"adapter": "laugh_factory", "url": "https://www.laughfactory.com/covina", "venue": "laugh-factory-covina", "category": "comedy"}, {"name": "Laugh Factory Covina", "neighborhood": "Covina", "address": "104 N Citrus Ave, Covina, CA 91723", "url": "https://www.laughfactory.com/covina"}),
        ({"adapter": "laugh_factory", "url": "https://www.laughfactory.com/long-beach", "venue": "laugh-factory-long-beach", "category": "comedy"}, {"name": "Laugh Factory Long Beach", "neighborhood": "Long Beach", "address": "151 S Pine Ave, Long Beach, CA 90802", "url": "https://www.laughfactory.com/long-beach"}),
        ({"adapter": "improv", "url": "https://improv.com/ontario/calendar/", "venue": "ontario-improv", "category": "comedy"}, {"name": "Ontario Improv", "neighborhood": "Ontario", "address": "4555 Mills Circle, Ontario, CA 91764", "url": "https://improv.com/ontario/"}),
    ],
    "las-vegas": [
        ({'adapter': 'ical_feed', 'url': 'https://calendar.google.com/calendar/ical/0e96e8678d86a90f47103f9914c988175b05b535e9272dfeaa9d8d4596789434%40group.calendar.google.com/public/basic.ics', 'venue': 'italian-american-club', 'category': 'music', 'skip': '^close|closed|holiday|meeting|private'}, {'name': 'Italian American Club', 'neighborhood': 'Paradise', 'address': '2333 E Sahara Ave, Las Vegas, NV 89104', 'url': 'https://www.iacvegas.com/'}),
        ({"adapter": "tribe_events", "url": "https://thespacelv.com", "venue": "the-space-lv", "name": "The Space"}, {"name": "The Space", "neighborhood": "Chinatown", "address": "3460 Cavaretta Ct, Las Vegas, NV 89103", "url": "https://thespacelv.com/"}),
    ],
    "cincinnati": [
        ({'adapter': 'wix_event_data', 'url': 'https://www.thebrightsidedayton.com/', 'venue': 'the-brightside-dayton', 'category': 'music', 'title_categories': [['silent disco|dance party', 'party'], ['movie party|dinner theater', 'film'], ['story slam', 'other']], 'skip': 'sound bath|tournament|series pass|trivia|karaoke|open mic|market|private'}, {'name': 'The Brightside', 'neighborhood': 'Dayton', 'address': '905 E 3rd St, Dayton, OH 45402', 'url': 'https://www.thebrightsidedayton.com/'}),
        ({'adapter': 'turntable', 'url': 'https://caffe-vivace.turntabletickets.com', 'venue': 'caffe-vivace', 'category': 'music'}, {'name': 'Caffè Vivace', 'neighborhood': 'Walnut Hills', 'address': '975 E McMillan St, Cincinnati, OH 45206', 'url': 'https://caffevivace.com/'}),
        ({'adapter': 'simpletix_pinboard', 'label': 'commonwealth comedy club', 'url': 'https://commonwealthcomedyclub.simpletix.com/', 'application': '3cdc61db-50ec-40be-97b4-c2591cccad37', 'venue': 'commonwealth-comedy-club', 'category': 'comedy', 'uncaps': True, 'skip': 'open mic|class\\b|workshop', 'trim': '\\s*presented by commonwealth(?: comedy club)?\\s*$'}, {'name': 'Commonwealth Comedy Club', 'neighborhood': 'Dayton, KY', 'address': '522 5th Ave, Dayton, KY 41074', 'url': 'https://www.commonwealthcomedyclub.com/'}),
        ({'adapter': 'event_pages', 'url': 'https://www.northsidetav.com/', 'link': 'https://www\\.northsidetav\\.com/events?/[^"]+', 'limit': 80, 'delay': 0.5, 'venue_map': {'.': 'northside-tavern-oh'}, 'venue': 'northside-tavern-oh', 'category': 'music', 'skip': 'karaoke|trivia|market'}, {'name': 'Northside Tavern', 'neighborhood': 'Northside', 'address': '4163 Hamilton Ave, Cincinnati, OH 45223', 'url': 'https://www.northsidetav.com/'}),
        ({'adapter': 'tribe_events', 'url': 'https://www.the20thcenturytheater.com', 'venue': 'the-20th-century-theater', 'name': 'The 20th Century Theater', 'category': 'music'}, {'name': 'The 20th Century Theater', 'neighborhood': 'Oakley', 'address': '3021 Madison Rd, Cincinnati, OH 45209', 'url': 'https://www.the20thcenturytheater.com/'}),
        ({'adapter': 'heading_cards', 'url': 'https://www.motrpub.com/shows', 'venue': 'motr-pub', 'card': '<div class="blog-wrapper three-column-(?:flex|row) views-row"', 'clock': 'event-time">(?:[^<]*?doors,\\s*)?(\\d{1,2})(?::(\\d\\d))?', 'category': 'music', 'skip': 'karaoke|open mic|bar opens|merry xmas'}, {'name': 'MOTR Pub', 'neighborhood': 'Over-the-Rhine', 'address': '1345 Main St, Cincinnati, OH 45202', 'url': 'https://www.motrpub.com/'}),
        ({'adapter': 'heading_cards', 'url': 'https://www.woodwardtheater.com/shows', 'venue': 'woodward-theater', 'card': '<div class="blog-wrapper three-column-(?:flex|row) views-row"', 'clock': 'event-time">(?:[^<]*?doors,\\s*)?(\\d{1,2})(?::(\\d\\d))?', 'category': 'music', 'skip': 'market|cameo cincy|film collective|tovarishch|kumite|susan rice'}, {'name': 'Woodward Theater', 'neighborhood': 'Over-the-Rhine', 'address': '1404 Main St, Cincinnati, OH 45202', 'url': 'https://www.woodwardtheater.com/'}),
        ({"adapter": "squarespace_events", "url": "https://mansionhilltavern.com/shows", "venue": "mansion-hill-tavern", "category": "music"}, {"name": "Mansion Hill Tavern", "neighborhood": "Newport, KY", "address": "502 Washington Ave, Newport, KY 41071", "url": "https://mansionhilltavern.com/"}),
        ({"adapter": "tribe_events", "url": "https://cometbar.com", "venue": "the-comet-cincinnati", "name": "The Comet", "category": "music", "skip": "brunch|trivia|karaoke"}, {"name": "The Comet", "neighborhood": "Northside", "address": "4579 Hamilton Ave, Cincinnati, OH 45223", "url": "https://cometbar.com/"}),
        ({"adapter": "museum_cards", "label": "taft museum", "url": "https://www.taftmuseum.org/exhibitions/", "venue": "taft-museum-of-art", "card": "href=\"/exhibitions/", "kind": "exhibition", "skip": "give and join"}, {"name": "Taft Museum of Art", "neighborhood": "Downtown", "address": "316 Pike St, Cincinnati, OH 45202", "url": "https://www.taftmuseum.org/"}),
    ],
    "raleigh-durham": [
        ({'adapter': 'alamo', 'label': 'alamo raleigh', 'category': 'film', 'url': 'https://drafthouse.com/s/mother/v2/schedule/market/raleigh', 'site': 'https://drafthouse.com/raleigh', 'venue': 'alamo-raleigh'}, {'name': 'Alamo Drafthouse Raleigh', 'neighborhood': 'East Raleigh', 'address': '2116-D New Bern Ave, Raleigh, NC 27610', 'url': 'https://drafthouse.com/raleigh'}),
        ({'adapter': 'webflow_shows', 'url': 'https://www.pourhouseraleigh.com/calendar', 'venue': 'pour-house-music-hall', 'card': 'uui-layout88_item-2 w-dyn-item', 'title': 'uui-heading-xxsmall-4', 'first_clock': True, 'category': 'music', 'trim': '^\\(\\d+\\+\\)\\s*', 'title_categories': [['dance party|after party|\\bdj\\b|dancefloor', 'party'], ['comedy', 'comedy']]}, {'name': 'The Pour House Music Hall', 'neighborhood': 'Downtown Raleigh', 'address': '224 S Blount St, Raleigh, NC 27601', 'url': 'https://www.pourhouseraleigh.com/'}),
        ({'adapter': 'rockhouse', 'url': 'https://thecarytheater.com/events/', 'venue': 'the-cary-theater', 'category': 'film', 'title_categories': [['sing-?along|concert|live\\b', 'music'], ['comedy|stand-?up', 'comedy']]}, {'name': 'The Cary Theater', 'neighborhood': 'Downtown Cary', 'address': '122 E Chatham St, Cary, NC 27511', 'url': 'https://thecarytheater.com/'}),
        ({'adapter': 'venuepilot', 'accounts': [3095], 'venue': 'rubies-on-five-points', 'site': 'https://rubiesnc.com/', 'url': 'https://rubiesnc.com/', 'category': 'music', 'skip': 'karaoke|trivia|open mic|build-a-band|free week', 'title_categories': [['\\bdj\\b|dance party|byov|rumba|\\bprom\\b', 'party'], ['comedy', 'comedy']]}, {'name': 'Rubies on Five Points', 'neighborhood': 'Downtown Durham', 'address': '347B W Main St, Durham, NC 27701', 'url': 'https://rubiesnc.com/'}),
        ({'adapter': 'sugar_month_grid', 'url': 'https://caverntavern.com/full-calendar/', 'venue': 'the-cave-chapel-hill', 'category': 'music', 'skip': 'calendar$|birthday|private'}, {'name': 'The Cave', 'neighborhood': 'Chapel Hill', 'address': '452 1/2 W Franklin St, Chapel Hill, NC 27516', 'url': 'https://caverntavern.com/'}),
        ({'adapter': 'venuepilot', 'accounts': [2820], 'venue': 'pinhook', 'site': 'https://www.thepinhook.com/', 'url': 'https://www.thepinhook.com/', 'category': 'music', 'skip': 'karaoke|trivia', 'title_categories': [['line danc|dance night|dance party|drag', 'party']]}, {'name': 'The Pinhook', 'neighborhood': 'Downtown Durham', 'address': '117 W Main St, Durham, NC 27701', 'url': 'https://www.thepinhook.com/'}),
        ({'adapter': 'heading_cards', 'url': 'https://www.kingsraleigh.com/', 'venue': 'kings-raleigh', 'card': '<a href="[^"]+" class="cover"></a>|<td class="body"', 'category': 'music', 'skip': 'private event'}, {'name': 'Kings', 'neighborhood': 'Downtown Raleigh', 'address': '14 W Martin St, Raleigh, NC 27601', 'url': 'https://www.kingsraleigh.com/'}),
        ({"adapter": "rockhouse", "url": "https://lincolntheatre.com/", "venue": "lincoln-theatre-nc", "category": "music"}, {"name": "Lincoln Theatre", "neighborhood": "Downtown Raleigh", "address": "126 E Cabarrus St, Raleigh, NC 27601", "url": "https://lincolntheatre.com/"}),
        ({"adapter": "rockhouse", "url": "https://catscradle.com/", "venue": "cat-s-cradle", "category": "music"}, {"name": "Cat's Cradle", "neighborhood": "Carrboro", "address": "300 E Main St, Carrboro, NC 27510", "url": "https://catscradle.com/"}),
        ({"adapter": "live_nation", "url": "https://www.goodnightscomedy.com/", "venue": "goodnights-comedy-club", "category": "comedy"}, {"name": "Goodnights Comedy Club", "neighborhood": "Raleigh", "address": "401 Woodburn Rd, Raleigh, NC 27605", "url": "https://www.goodnightscomedy.com/"}),
        ({"adapter": "venuepilot", "accounts": [477], "venue": "haw-river-ballroom", "site": "https://www.hawriverballroom.com/", "url": "https://www.hawriverballroom.com/", "category": "music"}, {"name": "Haw River Ballroom", "neighborhood": "Saxapahaw", "address": "1711 Saxapahaw-Bethlehem Church Rd, Saxapahaw, NC 27340", "url": "https://www.hawriverballroom.com/"}),
        ({"adapter": "rockhouse", "url": "https://local506.com/", "venue": "local-506", "category": "music"}, {"name": "Local 506", "neighborhood": "Chapel Hill", "address": "506 W Franklin St, Chapel Hill, NC 27516", "url": "https://local506.com/"}),
        ({"adapter": "squarespace_events", "url": "https://www.neptunesraleigh.com/events", "venue": "neptunes-parlour", "category": "music", "skip": "karaoke|karoake|open decks|trivia"}, {"name": "Neptunes Parlour", "neighborhood": "Downtown Raleigh", "address": "14 W Martin St, Raleigh, NC 27601", "url": "https://www.neptunesraleigh.com/"}),
        ({"adapter": "json_ld_exhibitions", "label": "ackland", "url": "https://events.ackland.org/events/", "venue": "ackland-art-museum", "skip": "^tour"}, {"name": "Ackland Art Museum", "neighborhood": "Chapel Hill", "address": "101 S Columbia St, Chapel Hill, NC 27514", "url": "https://ackland.org/"}),
    ],
    "columbus": [
        ({'adapter': 'event_pages', 'label': 'gateway film center', 'url': 'https://gatewayfilmcenter.org/', 'link': 'https://gatewayfilmcenter.org/movies/[^\\"/]+/', 'local_time': True, 'venue': 'gateway-film-center', 'category': 'film', 'trim': '\\s+-\\s+\\d{1,2}/\\d{1,2}/\\d{2}\\s+@.*$'}, {'name': 'Gateway Film Center', 'neighborhood': 'University District', 'address': '1550 N High St, Columbus, OH 43201', 'url': 'https://gatewayfilmcenter.org/'}),
        ({'adapter': 'event_pages', 'label': 'gateway film center upcoming', 'url': 'https://gatewayfilmcenter.org/our-program/upcoming-films/', 'link': 'https://gatewayfilmcenter.org/movies/[^\\"/]+/', 'local_time': True, 'venue': 'gateway-film-center', 'category': 'film', 'trim': '\\s+-\\s+\\d{1,2}/\\d{1,2}/\\d{2}\\s+@.*$'}, None),
        ({'adapter': 'bricks_calendar', 'url': 'https://shadowboxlive.org/calendar/', 'venue': 'shadowbox-live', 'category': 'theater'}, {'name': 'Shadowbox Live', 'neighborhood': 'Brewery District', 'address': '503 S Front St, Columbus, OH 43215', 'url': 'https://shadowboxlive.org/'}),
        ({'adapter': 'ticketleap_listing', 'url': 'https://www.ticketleap.events/events/ramblinghousemusicbar', 'venue': 'rambling-house', 'category': 'music', 'skip': 'private event'}, {'name': 'Rambling House Music Bar', 'neighborhood': 'North Linden', 'address': '310 E Hudson St, Columbus, OH 43202', 'url': 'https://www.ramblinghousemusic.com/'}),
        ({'adapter': 'tribe_events', 'url': 'https://columbusjazz.org', 'label': 'columbus jazz orchestra', 'citywide': True, 'name': 'Columbus Jazz Orchestra', 'category': 'music', 'venue_map': {'^lincoln theat': 'lincoln-theatre-columbus', 'natalie.*grandview': 'natalie-s-grandview', 'davidson theat': 'speaker-jo-ann-davidson-theatre', '^palace theat': 'palace-theatre-columbus'}, 'skip': '\\bPBJ\\b|youth|workshop|class\\b|camp\\b', 'skip_places': 'library', 'fill_only': True}, None),
        ({'adapter': 'tribe_events', 'url': 'https://columbussymphony.com', 'label': 'columbus symphony', 'citywide': True, 'name': 'Columbus Symphony', 'category': 'music', 'venue_map': {'^lincoln theat': 'lincoln-theatre-columbus', 'natalie.*grandview': 'natalie-s-grandview', 'davidson theat': 'speaker-jo-ann-davidson-theatre', '^palace theat': 'palace-theatre-columbus'}, 'skip': 'youth|workshop|class\\b|camp\\b', 'skip_places': 'lancaster|faith memorial|high school|church', 'fill_only': True}, None),
        ({"adapter": "nightjar_cinema", "url": "https://lincolntheatrecolumbus.com/events/", "venue": "lincoln-theatre-columbus"}, {"name": "Lincoln Theatre", "neighborhood": "King-Lincoln Bronzeville", "address": "769 E Long St, Columbus, OH 43203", "url": "https://lincolntheatrecolumbus.com/"}),
        ({"adapter": "ticketweb_plugin", "url": "https://aceofcupsbar.com/", "venue": "ace-of-cups", "category": "music"}, {"name": "Ace of Cups", "neighborhood": "Old North", "address": "2619 N High St, Columbus, OH 43202", "url": "https://aceofcupsbar.com/"}),
        ({"adapter": "tribe_events", "url": "https://nataliesgrandview.com", "venue": "natalie-s-grandview", "name": "Natalie's Grandview", "category": "music", "skip": "trivia|brunch|private"}, {"name": "Natalie's Grandview", "neighborhood": "Grandview", "address": "945 King Ave, Columbus, OH 43212", "url": "https://nataliesgrandview.com/"}),
        ({"adapter": "museum_cards", "label": "wexner center", "url": "https://wexarts.org/exhibitions", "venue": "wexner-center-for-the-arts", "card": "href=\"/exhibitions/", "kind": "exhibition"}, {"name": "Wexner Center for the Arts", "neighborhood": "University District", "address": "1871 N High St, Columbus, OH 43210", "url": "https://wexarts.org/"}),
    ],
    "milwaukee": [
        ({'adapter': 'calendar_button_pages', 'label': 'milwaukee film', 'url': 'https://mkefilm.org/whats-playing/', 'link': '/films/[0-9a-f]{24}/?', 'category': 'film', 'venue_map': {'oriental': ['oriental-theatre', {'name': 'Oriental Theatre', 'neighborhood': 'East Side', 'address': '2230 N Farwell Ave, Milwaukee, WI 53202'}], 'downer': ['downer-theatre', {'name': 'Downer Theatre', 'neighborhood': 'East Side', 'address': '2589 N Downer Ave, Milwaukee, WI 53211'}], 'times cinema': ['times-cinema', {'name': 'Times Cinema', 'neighborhood': 'Washington Heights', 'address': '5906 W Vliet St, Milwaukee, WI 53208'}]}}, None),
        ({'adapter': 'tribe_events', 'url': 'https://linnemans.com', 'venue': 'linnemans-riverwest-inn', 'name': "Linneman's Riverwest Inn", 'category': 'music', 'skip': '^closed|open mic|open jam|open stage|featured reader|trivia|karaoke', 'trim': '\\s*\\*\\s*\\w+ \\d{1,2}, \\d{4}\\s*$'}, {'name': "Linneman's Riverwest Inn", 'neighborhood': 'Riverwest', 'address': '1001 E Locust St, Milwaukee, WI 53212', 'url': 'https://linnemans.com/'}),
        ({'adapter': 'venuepilot', 'accounts': [2581], 'venue': 'anodyne-walkers-point', 'site': 'https://anodynecoffee.com/pages/concerts', 'url': 'https://anodynecoffee.com/pages/concerts', 'category': 'music', 'title_categories': [['^the moth\\b', 'other']]}, {'name': "Anodyne Coffee Roasting (Walker's Point)", 'neighborhood': "Walker's Point", 'address': '224 W Bruce St, Milwaukee, WI 53204', 'url': 'https://anodynecoffee.com/pages/concerts'}),
        ({'adapter': 'squarespace_events', 'url': 'https://falconbowlmke.com/events', 'venue': 'falcon-bowl', 'category': 'music', 'uncaps': True, 'skip': 'league|open bowl|private|karaoke|trivia|open mic|game night|market', 'title_categories': [['comedy|comedian|stand-?up', 'comedy'], ['\\bdj\\b|dance party|emo night', 'party']]}, {'name': 'Falcon Bowl', 'neighborhood': 'Riverwest', 'address': '801 E Clarke St, Milwaukee, WI 53212', 'url': 'https://falconbowlmke.com/'}),
        ({'adapter': 'live_nation', 'url': 'https://themiramartheatre.com/events/', 'venue': 'miramar-theatre', 'category': 'music', 'title_categories': [['thursdays|tuesday|rewind|rave|double drop', 'party'], ['comedian|comedy', 'comedy']]}, {'name': 'Miramar Theatre', 'neighborhood': 'East Side', 'address': '2844 N Oakland Ave, Milwaukee, WI 53211', 'url': 'https://themiramartheatre.com/'}),
        ({'adapter': 'heading_cards', 'url': 'https://www.cactusclubmilwaukee.com/', 'venue': 'cactus-club', 'card': '<article class="eventEntry', 'heading': 'h2', 'category': 'music', 'skip': 'market|book club|blood drive|karaoke|tightknit|fibers club|poet'}, {'name': 'Cactus Club', 'neighborhood': 'Bay View', 'address': '2496 S Wentworth Ave, Milwaukee, WI 53207', 'url': 'https://www.cactusclubmilwaukee.com/'}),
        ({"adapter": "squarespace_events", "url": "https://www.mad-planet.net/events", "venue": "mad-planet", "category": "party"}, {"name": "Mad Planet", "neighborhood": "Riverwest", "address": "533 E Center St, Milwaukee, WI 53212", "url": "https://www.mad-planet.net/"}),
        ({"adapter": "tribe_events", "url": "https://mysugarmaple.com", "venue": "sugar-maple", "name": "Sugar Maple", "category": "music"}, {"name": "Sugar Maple", "neighborhood": "Bay View", "address": "441 E Lincoln Ave, Milwaukee, WI 53207", "url": "https://mysugarmaple.com/"}),
        ({"adapter": "squarespace_events", "url": "https://www.cooperagemke.com/upcoming-events", "venue": "the-cooperage", "category": "music", "skip": "private event"}, {"name": "The Cooperage", "neighborhood": "Walker's Point", "address": "822 S Water St, Milwaukee, WI 53204", "url": "https://www.cooperagemke.com/"}),
        ({"adapter": "tribe_events", "url": "https://mam.org/events", "venue": "milwaukee-art-museum", "name": "Milwaukee Art Museum", "category": "museum", "skip": "drop-in|story time|artpack|special museum hours|yoga|holiday marketplace|\\btours?\\b|members"}, {"name": "Milwaukee Art Museum", "neighborhood": "Lakefront", "address": "700 N Art Museum Dr, Milwaukee, WI 53202", "url": "https://mam.org/"}),
    ],
    "memphis": [
        ({"adapter": "squarespace_events", "url": "https://www.gpacweb.com/event-list", "venue": "germantown-performing-arts-centre", "skip": "visual arts reception|school matinee|peanut butter & jam|creative arts ensemble"}, {"name": "Germantown Performing Arts Centre", "neighborhood": "Germantown", "address": "1801 Exeter Rd, Germantown, TN 38138", "url": "https://www.gpacweb.com/"}),
        ({"adapter": "rockhouse", "url": "https://hitonecafe.com/", "venue": "hi-tone", "trim": "\\s*\\[[^\\]]*room[^\\]]*\\]", "skip": "bingo|open mic|flea market|academy"}, {"name": "Hi-Tone", "neighborhood": "Crosstown", "address": "282 N Cleveland St, Memphis, TN 38104", "url": "https://hitonecafe.com/"}),
        ({"adapter": "ical_feed", "label": "artsmemphis calendar", "url": "https://timelyapp.time.ly/api/calendars/54733263/export?format=ics&target=copy", "venue": "artsmemphis-calendar", "by_location": True, "category": "other", "venue_map": {"^orpheum": "the-orpheum-theatre-memphis", "^halloran": "halloran-centre-at-the-orpheum-theatre-memphis", "^cannon center": "cannon-center-for-the-performing-arts", "^fedexforum": "fedexforum", "^reformation memphis": "reformation-memphis", "^artsmemphis$": "artsmemphis-calendar"}, "categories": [["exhibition|visual arts", "museum"], ["theatre|dance|literary", "theater"], ["film", "film"], ["music", "music"], ["performing arts", "theater"]], "skip": "^register:|class(es)?\\b|camp\\b|audition|workshop|memphis artist series|lessons|figure drawing|caterpillar club|project grow|repair days|market\\b|\\bclub\\b|ages \\d|mini masters|munch and learn|toddler"}, None),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["the-green-room-at-crosstown-arts-7gk6"], "venue": "the-green-room-at-crosstown-arts"}, {"name": "The Green Room at Crosstown Arts", "neighborhood": "Memphis", "address": "1350 Concourse Avenue, Memphis, Tennessee 38104", "url": "https://dice.fm/venue/the-green-room-at-crosstown-arts-7gk6"}),
    ],
    "louisville": [
        ({'adapter': 'tribe_events', 'label': 'kentucky shakespeare', 'url': 'https://kyshakespeare.com', 'category': 'theater', 'places': {'pamela brown|actors theatre': ['actors-theatre-of-louisville-pamela-brown-auditorium', {'name': 'Actors Theatre of Louisville - Pamela Brown Auditorium', 'neighborhood': 'Downtown', 'address': '316 W Main St, Louisville, KY 40202'}], 'central park|ramey': ['kentucky-shakespeare-central-park', {'name': 'C. Douglass Ramey Amphitheater, Central Park', 'neighborhood': 'Old Louisville', 'address': '1340 S 4th St, Louisville, KY 40208'}]}}, None),
        ({'adapter': 'seatengine', 'url': 'https://www.planetofthetapes.biz/events', 'venue': 'planet-of-the-tapes', 'category': 'comedy', 'skip': 'trivia|-oke\\b|karaoke|open mic', 'title_categories': [['\\blive\\b|band|concert', 'music']]}, {'name': 'Planet of the Tapes', 'neighborhood': 'Original Highlands', 'address': '640 Barret Ave, Louisville, KY 40204', 'url': 'https://www.planetofthetapes.biz/'}),
        ({'adapter': 'carbonhouse_cards', 'url': 'https://www.kentuckyperformingarts.org/events/venue/bomhard-theater', 'venue': 'bomhard-theater', 'category': 'music', 'title_categories': [['comed|poundstone|berens|mccusker|stand-?up', 'comedy'], ['dance|ballet|pageant|musical|\\bplay\\b|stageone', 'theater'], ['the moth|lecture|author|in conversation|larson', 'other']]}, {'name': 'Bomhard Theater (Kentucky Center)', 'neighborhood': 'Downtown', 'address': '501 W Main St, Louisville, KY 40202', 'url': 'https://www.kentuckyperformingarts.org/events/venue/bomhard-theater'}),
        ({"adapter": "event_pages", "label": "louisville jazz society calendar", "url": "https://louisvillejazz.org/events/", "link": "https://louisvillejazz\\.org/event/[^\"/]+/?", "local_time": True, "venue": "louisville-jazz-society-calendar", "category": "music", "skip_places": "^(tbd|tba|online|virtual)\\b|west baden"}, None),
        ({"adapter": "live_nation", "url": "https://headlinerslouisville.com/events", "venue": "headliners-music-hall"}, {"name": "Headliners Music Hall", "neighborhood": "Clifton", "address": "1386 Lexington Rd, Louisville, KY 40206", "url": "https://www.headlinerslouisville.com/"}),
        ({"adapter": "nightjar_cinema", "url": "https://www.louisvillecomedy.com/calendar", "venue": "louisville-comedy-club", "category": "comedy"}, {"name": "Louisville Comedy Club", "neighborhood": "Downtown", "address": "110 W Main St, Louisville, KY 40202", "url": "https://www.louisvillecomedy.com/"}),
        ({"adapter": "tribe_events", "url": "https://www.speedmuseum.org/", "venue": "speed-art-museum", "name": "Speed Art Museum", "category": "museum", "skip": "drop-in tour|member"}, {"name": "Speed Art Museum", "neighborhood": "Old Louisville", "address": "2035 S Third St, Louisville, KY 40208", "url": "https://www.speedmuseum.org/"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["portal-q7eo"], "venue": "portal"}, {"name": "PORTAL", "neighborhood": "Louisville", "address": "1512 Portland Avenue, Louisville, Kentucky 40203", "url": "https://dice.fm/venue/portal-q7eo"}),
    ],
    "sacramento": [
        ({'adapter': 'tribe_events', 'url': 'https://capstage.org', 'venue': 'capital-stage', 'category': 'theater', 'skip': 'wine wednesday|beer friday|capchat|special event|asl interpreted|community night|opening night'}, {'name': 'Capital Stage', 'neighborhood': 'Midtown', 'address': '2215 J St, Sacramento, CA 95816', 'url': 'https://capstage.org/'}),
        ({'adapter': 'rockhouse', 'url': 'https://www.harlows.com/events/', 'venue': 'harlow-s', 'rooms': {'/the-starlet-room/': ['the-starlet-room', {'name': 'The Starlet Room', 'neighborhood': 'Midtown', 'address': '2708 J St, Sacramento, CA 95816'}]}, 'category': 'music', 'skip': '^cancel|private'}, {'name': "Harlow's", 'neighborhood': 'Midtown', 'address': '2708 J St, Sacramento, CA 95816', 'url': 'https://www.harlows.com/'}),
        ({'adapter': 'heading_cards', 'url': 'https://theoldironsides.com/', 'venue': 'old-ironsides', 'card': '<div class="event-list-item"', 'category': 'music'}, {'name': 'The Old Ironsides', 'neighborhood': 'Downtown', 'address': '1901 10th St, Sacramento, CA 95811', 'url': 'https://theoldironsides.com/'}),
        ({'adapter': 'heading_cards', 'url': 'https://goldfieldtradingpost.com/', 'venue': 'goldfield-trading-post-roseville', 'card': '<article id="post-', 'category': 'music'}, {'name': 'Goldfield Trading Post', 'neighborhood': 'Roseville', 'address': '238 Vernon St, Roseville, CA 95678', 'url': 'https://goldfieldtradingpost.com/'}),
        ({"adapter": "live_nation", "url": "https://www.laughsunlimited.com/", "venue": "laughs-unlimited", "category": "comedy"}, {"name": "Laughs Unlimited", "neighborhood": "Old Sacramento", "address": "1207 Front St, Sacramento, CA 95814", "url": "https://www.laughsunlimited.com/"}),
        ({"adapter": "artsopolis", "label": "sacramento365 museums", "url": "https://sacramento365.com/categories/museums/", "venue": "sacramento365-museums", "category": "museum", "skip": "tiny tot|sensory|\\bplay\\b|toddler|storytime|story time|camp\\b|member"}, None),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["the-flamingo-house-xnka"], "venue": "the-flamingo-house"}, {"name": "The Flamingo House ", "neighborhood": "Sacramento", "address": "2315 K St, Sacramento, CA 95816", "url": "https://dice.fm/venue/the-flamingo-house-xnka"}),
    ],
    "orlando": [
        ({'adapter': 'ticket_date_pages', 'url': 'https://enzian.org/', 'link': '/film/[a-z0-9-]+', 'venue': 'enzian', 'category': 'film', 'skip': 'opening night party|gala'}, {'name': 'Enzian', 'neighborhood': 'Maitland', 'address': '1300 S Orlando Ave, Maitland, FL 32751', 'url': 'https://enzian.org/'}),
        ({'adapter': 'month_cells', 'url': 'https://www.sakcomedylab.com/calendar', 'month_url': '/%B-%Y', 'venue': 'sak-comedy-lab', 'category': 'comedy', 'day': '<!-- CALENDAR DAY -->', 'event': '<div style="margin-bottom:4px', 'title': 'class="calday">(.*?)</span>', 'skip': '\\bclass\\b|workshop|\\bjam\\b'}, {'name': 'SAK Comedy Lab', 'neighborhood': 'Downtown', 'address': '55 W Church St, Suite 211, Orlando, FL 32801', 'url': 'https://www.sakcomedylab.com/'}),
        ({'adapter': 'eventbrite_organizer', 'url': 'https://www.eventbrite.com/o/heidis-jazz-club-38166769213', 'venue': 'heidis-jazz-club', 'category': 'music', 'skip': 'open mic', 'trim': "\\s*live at heidi's jazz club\\s*$"}, {'name': "Heidi's Jazz Club", 'neighborhood': 'Cocoa Beach', 'address': '7 N Orlando Ave, Cocoa Beach, FL 32931', 'url': 'https://www.heidisjazzclub.com/'}),
        ({'adapter': 'event_type_cards', 'url': 'https://bynx.co/', 'venue': 'bynx', 'types': [['live music', 'music'], ['\\bdj\\b|vinyl', 'party'], ['theat', 'theater'], ['comedy', 'comedy']]}, {'name': 'Bynx', 'neighborhood': 'Downtown', 'address': '420 E Church St #118, Orlando, FL 32801', 'url': 'https://bynx.co/'}),
        ({'adapter': 'tribe_events', 'url': 'https://timucua.com', 'venue': 'timucua', 'name': 'Timucua', 'category': 'music', 'skip': 'artists. circle|poetry|open mic|listening session|body dialogue|timucua talks|jazz jam'}, {'name': 'Timucua', 'neighborhood': 'SoDo', 'address': '2000 S Summerlin Ave, Orlando, FL 32806', 'url': 'https://timucua.com/'}),
        ({"adapter": "tribe_events", "url": "https://omart.org/", "venue": "orlando-museum-of-art", "name": "Orlando Museum of Art", "category": "museum", "skip": "tour|gallery talks|museums on us|sketching|member"}, {"name": "Orlando Museum of Art", "neighborhood": "Loch Haven Park", "address": "2416 N Mills Ave, Orlando, FL 32803", "url": "https://omart.org/"}),
        ({"adapter": "astro_shows", "url": "https://www.tuffysmusicbox.com/events/", "venue": "tuffys-music-box", "category": "music", "skip": "dance fusion class|class$"}, {"name": "Tuffy's Music Box", "neighborhood": "Sanford", "address": "200 Myrtle Ave, Sanford, FL 32771", "url": "https://www.tuffysmusicbox.com/"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["elixir-orlando-m5pr"], "venue": "elixir-orlando"}, {"name": "Elixir Orlando", "neighborhood": "Orlando", "address": "9 W Washington St, Orlando, FL 32801", "url": "https://dice.fm/venue/elixir-orlando-m5pr"}),
    ],
    "tampa-bay": [
        ({'adapter': 'eventbrite_organizer', 'url': 'https://www.eventbrite.com/o/the-orpheum-13734523350', 'venue': 'the-orpheum', 'category': 'music', 'skip': 'bingo|toy drive|re-?scheduled'}, {'name': 'The Orpheum', 'neighborhood': 'North Tampa', 'address': '14802 N Nebraska Ave, Tampa, FL 33613', 'url': 'https://www.theorpheum.com/'}),
        ({"adapter": "tribe_events", "url": "https://mfastpete.org/", "venue": "museum-of-fine-arts-st-petersburg", "name": "Museum of Fine Arts St. Petersburg", "category": "museum", "skip": "\\btours?\\b|class\\b|classes|workshop|camp\\b|members?\\b|story ?time|toddler|homeschool|sensory|yoga|rental|field trip|birthday|educator|drop-in|family day|kids?\\b|preschool|meditation|virtual|online|closed|gala|donor|volunteer|teen|studio saturdays|outreach"}, {"name": "Museum of Fine Arts St. Petersburg", "neighborhood": "Downtown St. Pete", "address": "255 Beach Dr NE, St. Petersburg, FL 33701", "url": "https://mfastpete.org/"}),
        ({"adapter": "museum_cards", "label": "dali exhibitions", "url": "https://thedali.org/exhibits/current-exhibitions/", "venue": "the-dali-museum", "card": "href=\"https://thedali.org/exhibit/", "kind": "exhibition"}, {"name": "The Dalí Museum", "neighborhood": "St. Petersburg", "address": "1 Dali Blvd, St. Petersburg, FL 33701", "url": "https://thedali.org/"}),
        ({"adapter": "tribe_events", "url": "https://thedali.org/", "venue": "the-dali-museum", "name": "The Dali Museum", "category": "museum", "skip": "yoga|tour|member|sensory"}, {"name": "The Dalí Museum", "neighborhood": "St. Petersburg", "address": "1 Dali Blvd, St. Petersburg, FL 33701", "url": "https://thedali.org/"}),
        ({"adapter": "tribe_events", "url": "https://tampamuseum.org/", "venue": "tampa-museum-of-art", "name": "Tampa Museum of Art", "category": "museum", "skip": "gallery chats|drawing|ceramics|sketch|museums on us|study|class|member|camp|workshop|teens?|youth|educators?"}, {"name": "Tampa Museum of Art", "neighborhood": "Downtown Tampa", "address": "120 W Gasparilla Plaza, Tampa, FL 33602", "url": "https://tampamuseum.org/"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["armature-works-riverfront-nver5"], "venue": "armature-works-riverfront"}, {"name": "Armature Works Riverfront", "neighborhood": "Tampa", "address": "1910 North Ola Avenue, Tampa, Florida 33603", "url": "https://dice.fm/venue/armature-works-riverfront-nver5"}),
    ],
    "boise": [
        ({'adapter': 'event_pages', 'label': 'boise philharmonic calendar', 'url': 'https://boisephil.org/calendar/', 'link': 'https://boisephil.org/event/[^\\"/]+/', 'local_time': True, 'category': 'music', 'skip': 'nutcracker|brunch|encore ball|bpyo', 'venue_map': {'morrison': 'morrison-center-for-the-performing-arts', 'egyptian': 'the-egyptian-theatre', 'special events center': 'special-event-center-boise-state-university'}}, None),
        ({'adapter': 'squarespace_events', 'url': 'https://sapphireboise.com/sapphire-room', 'venue': 'sapphire-room', 'category': 'music'}, {'name': 'The Sapphire Room', 'neighborhood': 'Garden City', 'address': '2900 W Chinden Blvd, Garden City, ID 83714', 'url': 'https://sapphiresocietyboise.com/events'}),
        ({'adapter': 'ical_feed', 'url': 'https://calendar.google.com/calendar/ical/c_1c6f4a51dd60bc04d87fcfd89e01b7f9b211fbfba68c7034c5340cdc70338a5d%40group.calendar.google.com/public/basic.ics', 'venue': 'boise-hive', 'category': 'music', 'skip': 'support group|board of directors|meeting|reprise|open mic'}, {'name': 'Boise Hive', 'neighborhood': 'Bench', 'address': '3907 Custer Dr, Boise, ID 83705', 'url': 'https://boisehive.org/'}),
        ({'adapter': 'greek', 'url': 'https://www.loungeboise.com/tickets', 'venue': 'the-comedy-lounge', 'category': 'comedy', 'trim': '\\s+at The Comedy Lounge,? Boise\\s*$'}, {'name': 'The Comedy Lounge', 'neighborhood': 'Bench', 'address': '2417 Bank Dr, Boise, ID 83705', 'url': 'https://www.loungeboise.com/'}),
        ({'adapter': 'tribe_events', 'url': 'https://idahoshakespeare.org', 'venue': 'idaho-shakespeare-festival', 'name': 'Idaho Shakespeare Festival', 'category': 'theater'}, {'name': 'Idaho Shakespeare Festival Amphitheater', 'neighborhood': 'Barber Park', 'address': '5657 Warm Springs Ave, Boise, ID 83716', 'url': 'https://idahoshakespeare.org/'}),
        ({'adapter': 'heading_cards', 'url': 'https://www.neurolux.com/live-music/', 'venue': 'neurolux-lounge', 'card': '<div class="row fp_row">', 'heading': 'h2', 'category': 'music', 'fill_only': True, 'skip': 'karaoke'}, {'name': 'Neurolux Lounge', 'neighborhood': 'Downtown', 'address': '111 N 11th St, Boise, ID 83702', 'url': 'https://www.neurolux.com/'}),
        ({"adapter": "dice_venues", "label": "dice treefort music hall", "url": "https://dice.fm/venue/", "venues": ["treefort-music-hall-8qlw"], "venue": "treefort-music-hall", "category": "music"}, {"name": "Treefort Music Hall", "neighborhood": "Downtown", "address": "722 W Broad St, Boise, ID 83702", "url": "https://treefortmusichall.com/"}),
        ({"adapter": "museum_cards", "label": "boise art museum", "url": "https://boiseartmuseum.org/exhibitions/", "venue": "boise-art-museum", "card": "href=\"https://boiseartmuseum.org/exhibition/", "kind": "exhibition"}, {"name": "Boise Art Museum", "neighborhood": "Julia Davis Park", "address": "670 Julia Davis Dr, Boise, ID 83702", "url": "https://boiseartmuseum.org/"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["visual-arts-collective-3rdp"], "venue": "visual-arts-collective"}, {"name": "Visual Arts Collective", "neighborhood": "Garden City", "address": "3638 North Osage Street, Garden City, Idaho 83714", "url": "https://dice.fm/venue/visual-arts-collective-3rdp"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["the-shredder-5m5y"], "venue": "the-shredder"}, {"name": "The Shredder ", "neighborhood": "Boise", "address": "430 South 10th Street, Boise, Idaho 83702", "url": "https://dice.fm/venue/the-shredder-5m5y"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["julia-davis-park-5mnl"], "venue": "julia-davis-park"}, {"name": "Julia Davis Park", "neighborhood": "Boise", "address": "Julia Davis Park, 700 S Capitol Blvd, Boise, Idaho 83702", "url": "https://dice.fm/venue/julia-davis-park-5mnl"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["hap-hap-lounge-2nva"], "venue": "hap-hap-lounge"}, {"name": "Hap Hap Lounge", "neighborhood": "Boise", "address": "722 West Broad Street Second Floor, Boise, Idaho 83702", "url": "https://dice.fm/venue/hap-hap-lounge-2nva"}),
    ],
    "phoenix": [
        ({'adapter': 'squarespace_events', 'url': 'https://yuccatap.com/events', 'venue': 'yucca-tap-room', 'category': 'music', 'skip': 'open mic|networking|flea swap'}, {'name': 'Yucca Tap Room', 'neighborhood': 'Tempe', 'address': '29 W Southern Ave, Tempe, AZ 85282', 'url': 'https://yuccatap.com/'}),
        ({"adapter": "live_nation", "url": "https://www.tempeimprov.com/", "venue": "tempe-improv", "category": "comedy"}, {"name": "Tempe Improv", "neighborhood": "Tempe", "address": "930 E University Dr, Tempe, AZ 85281", "url": "https://www.tempeimprov.com/"}),
        ({"adapter": "nightjar_cinema", "url": "https://phoenix.standuplive.com/calendar", "venue": "stand-up-live-phoenix", "category": "comedy"}, {"name": "Stand Up Live", "neighborhood": "Downtown", "address": "50 W Jefferson St, Phoenix, AZ 85003", "url": "https://phoenix.standuplive.com/"}),
        ({"adapter": "nightjar_cinema", "url": "https://www.desertridgeimprov.com/calendar", "venue": "desert-ridge-improv", "category": "comedy"}, {"name": "Desert Ridge Improv", "neighborhood": "Desert Ridge", "address": "21001 N Tatum Blvd, Phoenix, AZ 85050", "url": "https://www.desertridgeimprov.com/"}),
        ({"adapter": "squarespace_events", "url": "https://www.thedirtydrummer.com/events", "venue": "the-dirty-drummer", "category": "music", "skip": "trivia|karaoke"}, {"name": "The Dirty Drummer", "neighborhood": "Arcadia", "address": "2303 N 44th St, Phoenix, AZ 85008", "url": "https://www.thedirtydrummer.com/"}),
        ({"adapter": "json_ld_exhibitions", "label": "asu art museum", "url": "https://asuartmuseum.org/exhibitions-and-events/exhibitions/", "venue": "asu-art-museum"}, {"name": "ASU Art Museum", "neighborhood": "Tempe", "address": "51 E 10th St, Tempe, AZ 85281", "url": "https://asuartmuseum.org/"}),
        ({"adapter": "tribe_events", "url": "https://mim.org/", "venue": "musical-instrument-museum", "name": "Musical Instrument Museum", "category": "music", "skip": "mimkids|\\btours?\\b|members|closed|^experience |workshop|class\\b"}, {"name": "Musical Instrument Museum", "neighborhood": "North Phoenix", "address": "4725 E Mayo Blvd, Phoenix, AZ 85050", "url": "https://mim.org/"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["skysill-rooftop-lounge---the-westin-tempe-dkn6o"], "venue": "skysill-rooftop-lounge-the-westin-tempe"}, {"name": "Skysill Rooftop Lounge - The Westin Tempe", "neighborhood": "Tempe", "address": "11 East 7th Street, Tempe, Arizona 85281", "url": "https://dice.fm/venue/skysill-rooftop-lounge---the-westin-tempe-dkn6o"}),
    ],
    "seattle": [
        ({'adapter': 'siff_day_grid', 'label': 'siff cinema', 'category': 'film', 'url': 'https://www.siff.net/calendar?view=grid&date=%s', 'days': 14, 'venue': 'siff-cinema-uptown', 'cinemas': {'downtown': 'siff-cinema-downtown', 'uptown': 'siff-cinema-uptown'}, 'venue_info': {'siff-cinema-downtown': {'name': 'SIFF Cinema Downtown', 'neighborhood': 'Belltown', 'address': '2100 4th Ave, Seattle, WA 98121', 'url': 'https://www.siff.net/'}}}, {'name': 'SIFF Cinema Uptown', 'neighborhood': 'Lower Queen Anne', 'address': '511 Queen Anne Ave N, Seattle, WA 98109', 'url': 'https://www.siff.net/'}),
        ({'adapter': 'film_month_grid', 'label': 'grand illusion cinema', 'category': 'film', 'url': 'https://grandillusioncinema.org/calendar/', 'venue': 'grand-illusion-cinema'}, {'name': 'Grand Illusion Cinema', 'neighborhood': 'University District', 'address': '4730 University Way NE #1330, Seattle, WA 98105', 'url': 'https://grandillusioncinema.org/'}),
        ({'adapter': 'venuepilot', 'accounts': [3390], 'venue': 'add-a-ball', 'site': 'https://www.addaball.com/', 'url': 'https://www.addaball.com/', 'category': 'music'}, {'name': 'Add-A-Ball', 'neighborhood': 'Fremont', 'address': '315 N 36th St, Seattle, WA 98103', 'url': 'http://add-a-ball.com/'}),
        ({'adapter': 'squarespace_events', 'url': 'https://www.realarttacoma.com/calendar', 'venue': 'real-art-tacoma', 'category': 'music'}, {'name': 'Real Art Tacoma', 'neighborhood': 'Tacoma', 'address': '5412 S Tacoma Way, Tacoma, WA 98409', 'url': 'https://www.realarttacoma.com/'}),
        ({'adapter': 'entry_meta_posts', 'url': 'https://www.waywardmusic.org/', 'venue': 'chapel-performance-space', 'category': 'music'}, {'name': 'Chapel Performance Space (Wayward Music)', 'neighborhood': 'Wallingford', 'address': '4649 Sunnyside Ave N, Seattle, WA 98103', 'url': 'https://www.waywardmusic.org/'}),
        ({'adapter': 'ticketweb_plugin', 'url': 'https://chopsuey.com/', 'venue': 'chop-suey', 'category': 'music', 'skip': 'karaoke|trivia|gameshow|game show', 'title_categories': [['dance party|dance night|legendz', 'party']]}, {'name': 'Chop Suey', 'neighborhood': 'Capitol Hill', 'address': '1325 E Madison St, Seattle, WA 98122', 'url': 'https://chopsuey.com/'}),
        ({'adapter': 'webflow_shows', 'url': 'https://app.opendate.io/c/tractor-tavern-13?layout=iframe', 'venue': 'tractor-tavern', 'card': 'confirm-card', 'heading': 'strong', 'link': 'app\\.opendate\\.io/e/', 'category': 'music', 'fill_only': True}, {'name': 'Tractor Tavern', 'neighborhood': 'Ballard', 'address': '5213 Ballard Ave NW, Seattle, WA 98107', 'url': 'https://tractortavern.com/'}),
        ({"adapter": "tribe_events", "url": "https://www.tacomaartmuseum.org/", "venue": "tacoma-art-museum", "name": "Tacoma Art Museum", "category": "museum", "skip": "\\btours?\\b|class\\b|classes|workshop|camp\\b|members?\\b|story ?time|toddler|homeschool|sensory|yoga|rental|field trip|birthday|educator|drop-in|family day|kids?\\b|preschool|meditation|virtual|online|closed|gala|donor|volunteer|teen|free thursday|blood drive|creative aging|watercolor"}, {"name": "Tacoma Art Museum", "neighborhood": "Tacoma", "address": "1701 Pacific Ave, Tacoma, WA 98402", "url": "https://www.tacomaartmuseum.org/"}),
        ({"adapter": "tribe_events", "url": "https://www.unexpectedproductions.org", "venue": "unexpected-productions", "name": "Unexpected Productions", "category": "comedy", "skip": "class\\b|classes|workshop|creating stage|christmas eve|new year.s day"}, {"name": "Unexpected Productions (Market Theater)", "neighborhood": "Pike Place Market", "address": "1428 Post Alley, Seattle, WA 98101", "url": "https://www.unexpectedproductions.org/"}),
        ({"adapter": "nightjar_cinema", "url": "https://www.emeraldcitycomedy.com/calendar", "venue": "emerald-city-comedy-club", "category": "comedy"}, {"name": "Emerald City Comedy Club", "neighborhood": "Capitol Hill", "address": "210 Broadway E, Seattle, WA 98102", "url": "https://www.emeraldcitycomedy.com/"}),
        ({"adapter": "wix_events", "url": "https://www.seamonsterlounge.com/", "venue": "sea-monster-lounge", "category": "music"}, {"name": "Sea Monster Lounge", "neighborhood": "Wallingford", "address": "2202 N 45th St, Seattle, WA 98103", "url": "https://www.seamonsterlounge.com/"}),
        ({"adapter": "museum_cards", "label": "henry art gallery", "url": "https://henryart.org/", "venue": "henry-art-gallery", "card": "href=\"https://henryart.org/exhibitions/", "kind": "exhibition", "title": "c-1 fs28[^\"]*\">\\s*<p>(.*?)</p>"}, {"name": "Henry Art Gallery", "neighborhood": "University District", "address": "15th Ave NE & NE 41st St, Seattle, WA 98195", "url": "https://henryart.org/"}),
        ({"adapter": "museum_cards", "label": "nordic museum", "url": "https://nordicmuseum.org/exhibitions", "venue": "nordic-museum", "card": "split-content-panel__contents", "kind": "exhibition"}, {"name": "National Nordic Museum", "neighborhood": "Ballard", "address": "2655 NW Market St, Seattle, WA 98107", "url": "https://nordicmuseum.org/"}),
        ({"adapter": "wp_event_manager", "url": "https://theroyalroomseattle.com/calendar-2/", "venue": "the-royal-room", "category": "music"}, {"name": "The Royal Room", "neighborhood": "Columbia City", "address": "5000 Rainier Ave S, Seattle, WA 98118", "url": "https://theroyalroomseattle.com/"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["the-sunset-tavern-mdrk"], "venue": "the-sunset-tavern"}, {"name": "The Sunset Tavern", "neighborhood": "Ballard", "address": "5433 Ballard Ave NW, Seattle, WA 98107", "url": "https://sunsettavern.com/"}),
        ({"adapter": "bandzoogle", "url": "https://thetripledoor.net/", "venue": "triple-door"}, {"name": "The Triple Door", "neighborhood": "Downtown", "address": "216 Union St, Seattle, WA 98101", "url": "https://thetripledoor.net/"}),
        ({"adapter": "greek", "url": "https://centralsaloon.com/events/", "venue": "central-saloon", "category": "music"}, {"name": "Central Saloon", "neighborhood": "Pioneer Square", "address": "207 1st Ave S, Seattle, WA 98104", "url": "https://centralsaloon.com/"}),
        ({"adapter": "ticketweb_plugin", "url": "https://clockoutlounge.com/", "venue": "clock-out-lounge", "category": "music", "skip": "^closed$|private event"}, {"name": "Clock-Out Lounge", "neighborhood": "Beacon Hill", "address": "4864 Beacon Ave S, Seattle, WA 98108", "url": "https://clockoutlounge.com/"}),
        ({"adapter": "squarespace_events", "url": "https://seattlejazzfellowship.org/events", "venue": "seattle-jazz-fellowship", "category": "music"}, {"name": "Seattle Jazz Fellowship", "neighborhood": "Pioneer Square", "address": "103 S Main St, Seattle, WA 98104", "url": "https://seattlejazzfellowship.org/"}),
        ({"adapter": "greek", "url": "https://hiddenhall.com/events/calendar/", "venue": "hidden-hall", "category": "music"}, {"name": "Hidden Hall", "neighborhood": "Fremont", "address": "400 N 35th St, Seattle, WA 98103", "url": "https://hiddenhall.com/"}),
        ({"adapter": "seatengine", "url": "https://www.tacomacomedyclub.com/events", "venue": "tacoma-comedy-club", "category": "comedy"}, {"name": "Tacoma Comedy Club", "neighborhood": "Tacoma", "address": "933 Market St, Tacoma, WA 98402", "url": "https://www.tacomacomedyclub.com/"}),
    ],
    "bay-area": [
        ({'adapter': 'prekindle', 'url': 'https://www.prekindle.com/events/felton-music-hall', 'venue': 'felton-music-hall', 'category': 'music'}, {'name': 'Felton Music Hall', 'neighborhood': 'Felton', 'address': '6275 CA-9, Felton, CA 95018', 'url': 'https://www.feltonmusichall.com/'}),
        ({'adapter': 'squarespace_events', 'url': 'https://www.thecrepeplace.com/shows-list', 'venue': 'the-crepe-place', 'category': 'music', 'uncaps': True, 'trim': '[,!]?\\s*(?:(?:mon|tues|wednes|thurs|fri|satur|sun)day)\\b.*$'}, {'name': 'The Crepe Place', 'neighborhood': 'Santa Cruz', 'address': '1134 Soquel Ave, Santa Cruz, CA 95062', 'url': 'https://www.thecrepeplace.com/'}),
        ({'adapter': 'vbotickets', 'site_id': '0438C394-1535-4CE5-B45F-65BDCF82E024', 'url': 'https://hammertheatre.com/', 'days': 120, 'venue': 'hammer-theatre-center', 'category': 'theater', 'skip': 'candlelight', 'title_categories': [['quartet|orchestra|symphony|jazz|concert|band|trio|choir|chorale|philharmonic|recital', 'music'], ['comedy|comedian|stand-?up', 'comedy']]}, {'name': 'Hammer Theatre Center', 'neighborhood': 'Downtown San Jose', 'address': '101 Paseo de San Antonio, San Jose, CA 95113', 'url': 'https://hammertheatre.com/'}),
        ({'adapter': 'groundplan_calendar', 'url': 'https://livermorearts.org/event-calendar/', 'venue': 'bankhead-theater', 'category': 'music', 'skip_classes': 'xdgp_genre-(?:visual-arts|camps|classes)', 'skip': 'vip tour', 'trim': '\\s*-\\s*(?:almost sold out|selling fast|sold out)\\s*$', 'title_categories': [['theat(?:er|re) company|come from away|schoolhouse rock|nutcracker|ballet|trockadero|dance theat|christmas story|sopranos|fanciulla', 'theater'], ['hidden worlds|with anand varma', 'other']]}, {'name': 'Bankhead Theater', 'neighborhood': 'Livermore', 'address': '2400 First St, Livermore, CA 94550', 'url': 'https://livermorearts.org/'}),
        ({'adapter': 'wix_events_attr', 'url': 'https://meyhousejazz.com/', 'venue': 'meyhouse-jazz-palo-alto', 'category': 'music', 'rooms': {'palo-alto': 'meyhouse-jazz-palo-alto', 'san-ramon': ['meyhouse-jazz-san-ramon', {'name': 'Meyhouse Jazz San Ramon', 'neighborhood': 'San Ramon', 'address': '6000 Bollinger Canyon Rd, Suite 1505, San Ramon, CA 94583', 'url': 'https://meyhousejazz.com/'}]}, 'trim': '\\s*\\((?:mon|tue|wed|thu|fri|sat|sun)[^)]*\\)\\s*$'}, {'name': 'Meyhouse Jazz', 'neighborhood': 'Palo Alto', 'address': '640 Emerson St, Palo Alto, CA 94301', 'url': 'https://meyhousejazz.com/'}),
        ({"adapter": "museum_cards", "label": "ybca exhibitions", "url": "https://ybca.org/exhibitions/", "venue": "yerba-buena-center-for-the-arts", "card": "href=\"https://ybca.org/event/", "kind": "exhibition", "category": "museum"}, {"name": "Yerba Buena Center for the Arts", "neighborhood": "SoMa", "address": "701 Mission St, San Francisco, CA 94103", "url": "https://ybca.org/"}),
        ({"adapter": "nightjar_cinema", "url": "https://empresstheatre.org/all-shows/", "venue": "empress-theatre-vallejo"}, {"name": "Empress Theatre", "neighborhood": "Vallejo", "address": "330 Virginia St, Vallejo, CA 94590", "url": "https://empresstheatre.org/"}),
        ({"adapter": "nightjar_cinema", "url": "https://foxrwc.com/event-schedule", "venue": "fox-theatre-redwood-city"}, {"name": "Fox Theatre", "neighborhood": "Redwood City", "address": "2215 Broadway, Redwood City, CA 94063", "url": "https://foxrwc.com/"}),
        ({"adapter": "squarespace_events", "url": "https://piedmontpiano.com/calendar", "venue": "piedmont-piano-company", "category": "music"}, {"name": "Piedmont Piano Company", "neighborhood": "Oakland", "address": "1728 San Pablo Ave, Oakland, CA 94612", "url": "https://piedmontpiano.com/"}),
        ({"adapter": "squarespace_events", "url": "https://www.soundroom.org/events", "venue": "the-sound-room", "category": "music"}, {"name": "The Sound Room", "neighborhood": "Oakland", "address": "3022 Broadway, Oakland, CA 94611", "url": "https://www.soundroom.org/"}),
        ({"adapter": "ticketweb_plugin", "url": "https://www.feinsteinssf.com/calendar", "venue": "feinsteins-at-the-nikko", "category": "music"}, {"name": "Feinstein's at the Nikko", "neighborhood": "Union Square", "address": "222 Mason St, San Francisco, CA 94102", "url": "https://www.feinsteinssf.com/"}),
        ({"adapter": "tribe_events", "url": "https://mrtipplessf.com", "venue": "mr-tipples", "name": "Mr. Tipple's", "category": "music", "skip": "closed|private event"}, {"name": "Mr. Tipple's", "neighborhood": "Hayes Valley", "address": "39 Fell St, San Francisco, CA 94102", "url": "https://mrtipplessf.com/"}),
        ({"adapter": "turntable", "url": "https://blackcatsf.turntabletickets.com", "venue": "black-cat-sf", "category": "music"}, {"name": "Black Cat", "neighborhood": "Tenderloin", "address": "400 Eddy St, San Francisco, CA 94109", "url": "https://blackcatsf.com/"}),
        ({"adapter": "museum_cards", "label": "sfmoma", "url": "https://www.sfmoma.org/exhibitions/", "venue": "sfmoma", "card": "href=\"https://www.sfmoma.org/exhibition/", "kind": "exhibition"}, {"name": "SFMOMA", "neighborhood": "SoMa", "address": "151 Third St, San Francisco, CA 94103", "url": "https://www.sfmoma.org/"}),
        ({"adapter": "venuepilot", "accounts": [1228], "venue": "ashkenaz", "site": "https://www.ashkenaz.com/", "url": "https://www.ashkenaz.com/"}, {"name": "Ashkenaz Music & Dance Community Center", "neighborhood": "Berkeley", "address": "1317 San Pablo Ave, Berkeley, CA 94702", "url": "https://www.ashkenaz.com/"}),
    ],
    "san-antonio": [
        ({'adapter': 'alamo', 'label': 'alamo san antonio', 'category': 'film', 'url': 'https://drafthouse.com/s/mother/v2/schedule/market/san-antonio', 'site': 'https://drafthouse.com/san-antonio', 'venue': 'alamo-park-north', 'cinemas': {'Park North': 'alamo-park-north', 'Stone Oak': 'alamo-stone-oak'}}, {'name': 'Alamo Drafthouse Park North', 'neighborhood': 'North Central', 'address': '618 NW Loop 410, San Antonio, TX 78216', 'url': 'https://drafthouse.com/san-antonio'}),
        ({'adapter': 'restportal_events', 'cmpid': '68e004636378a', 'url': 'https://www.502bar.com/live-music-schedule-san-antonio.html', 'venue': '502-bar', 'category': 'music', 'months': 3, 'skip': 'open mic|karaoke|draft down|whisky wednesday|trivia|bingo'}, {'name': '502 Bar', 'neighborhood': 'North Central', 'address': '502 Embassy Oaks, San Antonio, TX 78216', 'url': 'https://www.502bar.com/'}),
        ({'adapter': 'wix_event_data', 'url': 'https://www.redbirdlisteningroom.com/', 'venue': 'the-redbird-listening-room', 'category': 'music', 'trim': '\\s*@\\s*the redbird.*$'}, {'name': 'The Redbird Listening Room', 'neighborhood': 'New Braunfels', 'address': '1260 S Business IH 35, New Braunfels, TX 78130', 'url': 'https://www.redbirdlisteningroom.com/'}),
        ({'adapter': 'tribe_events', 'url': 'https://gruenehall.com', 'venue': 'gruene-hall', 'name': 'Gruene Hall', 'category': 'music', 'skip': 'closed|swing dance lessons|hair of the dog'}, {'name': 'Gruene Hall', 'neighborhood': 'New Braunfels', 'address': '1281 Gruene Rd, New Braunfels, TX 78130', 'url': 'https://gruenehall.com/'}),
        ({'adapter': 'heading_cards', 'url': 'https://liveatfloores.com/', 'venue': 'john-t-floore-country-store', 'card': '<article class="event-listing', 'heading': 'h2', 'category': 'music', 'skip': 'closed|private|bbq lunch|dine and dance'}, {'name': 'John T. Floore Country Store', 'neighborhood': 'Helotes', 'address': '14492 Old Bandera Rd, Helotes, TX 78023', 'url': 'https://liveatfloores.com/'}),
        ({'adapter': 'heading_cards', 'url': 'https://www.stablehall.com/calendar', 'venue': 'stable-hall', 'card': '<div class="event-card-2-1"', 'heading': 'h2', 'category': 'music', 'skip': 'latin dance'}, {'name': 'Stable Hall', 'neighborhood': 'Pearl', 'address': '307 Pearl Pkwy, San Antonio, TX 78215', 'url': 'https://www.stablehall.com/'}),
        ({"adapter": "tribe_events", "url": "https://www.grapevineingruene.com", "venue": "the-grapevine-gruene", "name": "The Grapevine", "category": "music"}, {"name": "The Grapevine", "neighborhood": "Gruene", "address": "1612 Hunter Rd, New Braunfels, TX 78130", "url": "https://www.grapevineingruene.com/"}),
        ({"adapter": "museum_cards", "label": "san antonio museum of art", "url": "https://www.samuseum.org/artwork/exhibitions/", "venue": "san-antonio-museum-of-art", "card": "href=\"/artwork/exhibition/", "kind": "exhibition"}, {"name": "San Antonio Museum of Art", "neighborhood": "Museum Reach", "address": "200 W Jones Ave, San Antonio, TX 78215", "url": "https://www.samuseum.org/"}),
        ({"adapter": "tribe_events", "url": "https://brauntex.org", "name": "Brauntex Theatre", "venue": "brauntex-theatre"}, {"name": "Brauntex Theatre", "neighborhood": "New Braunfels", "address": "290 W San Antonio St, New Braunfels, TX", "url": "https://brauntex.org/"}),
        ({"adapter": "turntable", "url": "https://jazztx.turntabletickets.com", "venue": "jazz-tx", "category": "music"}, {"name": "Jazz TX", "neighborhood": "Pearl District", "address": "312 Pearl Pkwy, Bldg 6, Suite 6001, San Antonio, TX 78215", "url": "https://jazztx.com/"}),
    ],
    "houston": [
        ({'adapter': 'timely_pages', 'slug': 'uggqcowo', 'url': 'https://events.timely.fun/uggqcowo/', 'days': 45, 'venue': 'continental-club-houston', 'rooms': {'big top': ['big-top-lounge', {'name': "Shoeshine Charley's Big Top Lounge", 'neighborhood': 'Midtown', 'address': '3714 Main St, Houston, TX 77002', 'url': 'https://continentalclub.com/bigtoplounge'}], 'continental': 'continental-club-houston'}, 'category': 'music', 'skip': 'happy hour|nfl games|bloody mary|private party|is closed|^closed'}, {'name': 'Continental Club Houston', 'neighborhood': 'Midtown', 'address': '3700 Main St, Houston, TX 77002', 'url': 'https://continentalclub.com/houston'}),
        ({'adapter': 'bandzoogle', 'url': 'https://bferockclub.com/shows', 'venue': 'bfe-rock-club', 'category': 'music'}, {'name': 'BFE Rock Club', 'neighborhood': 'Northwest Houston', 'address': '11528 Jones Rd, Houston, TX 77070', 'url': 'https://bferockclub.com'}),
        ({'adapter': 'event_pages', 'label': "emmit's place", 'url': 'https://emmitsplace.com/events/', 'link': 'https://emmitsplace\\.com/events/[a-z0-9-]+/', 'venue': 'emmits-place', 'category': 'music', 'skip': '^closed'}, {'name': "Emmit's Place", 'neighborhood': 'Westbury', 'address': '4852 Benning Dr, Houston, TX 77035', 'url': 'https://emmitsplace.com'}),
        ({'adapter': 'ticketsauce_feed', 'url': 'https://events.outhousetickets.com/events/events_by_organization/66ba7388-4ee0-41d2-828e-322a0ad1e040/67182018-3164-4803-b349-02d20ad1e02d/0/0/0/true/true/true/true', 'venue': 'rowdys-spring', 'category': 'music'}, {'name': "Rowdy's Dance Hall Spring", 'neighborhood': 'Spring', 'address': '19959 Holzwarth Rd, Spring, TX 77388', 'url': 'https://rowdysdancehall.com/home/spring/'}),
        ({'adapter': 'ticketsauce_feed', 'url': 'https://events.outhousetickets.com/events/events_by_organization/66ba7388-4ee0-41d2-828e-322a0ad1e040/67182061-23c0-4aec-b8ac-0e7a0ad1e02d/0/0/0/true/true/true/true', 'venue': 'rowdys-webster', 'category': 'music'}, {'name': "Rowdy's Dance Hall Webster", 'neighborhood': 'Webster', 'address': '803 E NASA Pkwy, Suite 140, Webster, TX 77598', 'url': 'https://rowdysdancehall.com/home/webster/'}),
        ({'adapter': 'rustic_music', 'url': 'https://www.therustic.com/houston-uptown-park/music-events/', 'venue': 'rustic-uptown-park', 'category': 'music'}, {'name': 'The Rustic Uptown Park', 'neighborhood': 'Uptown', 'address': '1121 Uptown Park Blvd, Suite 4, Houston, TX 77056', 'url': 'https://www.therustic.com/houston-uptown-park/'}),
        ({'adapter': 'tribe_events', 'url': 'https://www.truckyard.com', 'params': {'categories': 'tunes'}, 'pages': 6, 'category': 'music', 'skip': 'happy hour|^trucks$', 'label': 'truck yard', 'places': {'Truck Yard Houston': ['truck-yard-houston', {'name': 'Truck Yard Houston', 'neighborhood': 'EaDo', 'address': '2118 Lamar St, Houston, TX 77003', 'url': 'https://www.truckyard.com'}]}}, None),
        ({'adapter': 'heading_cards', 'url': 'https://www.mcgonigels.com/', 'venue': 'mcgonigel-s-mucky-duck', 'card': '<div class="card h-100 tessera-show-card"', 'heading': 'h4', 'category': 'music', 'skip': 'open mic'}, {'name': "McGonigel's Mucky Duck", 'neighborhood': 'Upper Kirby', 'address': '2425 Norfolk St, Houston, TX 77098', 'url': 'https://www.mcgonigels.com/'}),
        ({'adapter': 'prekindle', 'url': 'https://www.prekindle.com/events/theheights', 'venue': 'heights-theater', 'category': 'music'}, {'name': 'Heights Theater', 'neighborhood': 'The Heights', 'address': '339 W 19th St, Houston, TX 77008', 'url': 'https://theheightstheater.com/'}),
        ({'adapter': 'squarespace_events', 'url': 'https://danelectros.com/event-archive', 'venue': 'dan-electro-s', 'category': 'music', 'skip': 'private|closed|happy hour|karaoke|mixer|networking|cookies|meowr|steak night|dawgs at'}, {'name': "Dan Electro's", 'neighborhood': 'The Heights', 'address': '1031 E 24th St, Houston, TX 77009', 'url': 'https://danelectros.com/'}),
        ({"adapter": "museum_cards", "label": "lawndale events", "url": "https://lawndaleartcenter.org/events/", "venue": "lawndale-art-center", "card": "href=\"https://lawndaleartcenter.org/event/", "category": "museum", "skip": "\\btours?\\b|class\\b|classes|workshop|camp\\b|members?\\b|story ?time|toddler|homeschool|sensory|yoga|rental|field trip|birthday|educator|drop-in|family day|kids?\\b|preschool|meditation|virtual|online|closed|gala|donor|volunteer|teen|brunch"}, {"name": "Lawndale Art Center", "neighborhood": "Museum District", "address": "4912 Main St, Houston, TX 77002", "url": "https://lawndaleartcenter.org/"}),
        ({"adapter": "tribe_events", "url": "https://camh.org/", "venue": "camh", "name": "Contemporary Arts Museum Houston", "category": "museum", "skip": "member|alumni"}, {"name": "Contemporary Arts Museum Houston", "neighborhood": "Museum District", "address": "5216 Montrose Blvd, Houston, TX 77006", "url": "https://camh.org/"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["wonky-power-g57ma"], "venue": "wonky-power"}, {"name": "Wonky Power", "neighborhood": "Houston", "address": "3534 Navigation Boulevard, Houston, Texas 77003", "url": "https://dice.fm/venue/wonky-power-g57ma"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["axelrad-w5wn"], "venue": "axelrad"}, {"name": "AXELRAD", "neighborhood": "Houston", "address": "1517 Alabama St, Houston, TX 77004", "url": "https://dice.fm/venue/axelrad-w5wn"}),
        ({"adapter": "turntable", "url": "https://docs-montrose.turntabletickets.com", "venue": "docs-houston", "category": "music"}, {"name": "Doc's Houston", "neighborhood": "Montrose", "address": "1201 Westheimer Rd, Houston, TX 77006", "url": "https://docsjazzclub.com/"}),
        ({"adapter": "prekindle", "url": "https://www.prekindle.com/events/oldquarteracousticcafe", "venue": "old-quarter-acoustic-cafe"}, {"name": "Old Quarter Acoustic Cafe", "neighborhood": "Galveston", "url": "https://oldquarteracousticcafe.com/"}),
    ],
    "atlanta": [
        ({'adapter': 'squarespace_events', 'url': 'https://www.eyedrum.org/calendar-events-performances-art-music', 'venue': 'eyedrum', 'category': 'music'}, {'name': 'Eyedrum', 'neighborhood': 'West End', 'address': '515 Ralph David Abernathy Blvd SW, Atlanta, GA 30312', 'url': 'https://www.eyedrum.org'}),
        ({'adapter': 'squarespace_events', 'url': 'https://www.dadsgarage.com/shows', 'venue': 'dads-garage', 'category': 'comedy', 'skip': '7 stages', 'title_categories': [['black nerd', 'theater']]}, {'name': "Dad's Garage Theatre", 'neighborhood': 'Old Fourth Ward', 'address': '569 Ezzard St SE, Atlanta, GA 30312', 'url': 'https://www.dadsgarage.com/'}),
        ({'adapter': 'freshtix', 'url': 'https://badearl.freshtix.com/', 'venue': 'the-earl', 'category': 'music'}, {'name': 'The EARL', 'neighborhood': 'East Atlanta Village', 'address': '488 Flat Shoals Ave SE, Atlanta, GA 30316', 'url': 'https://badearl.com/'}),
        ({'adapter': 'squarespace_events', 'url': 'https://www.boggssocial.com/events', 'venue': 'boggs-social-supply', 'category': 'music', 'skip': 'karaoke'}, {'name': 'Boggs Social & Supply', 'neighborhood': 'West End', 'address': '1310 White St SW, Atlanta, GA 30310', 'url': 'https://www.boggssocial.com/'}),
        ({"adapter": "live_nation", "url": "https://atlanta.heliumcomedy.com/", "venue": "helium-comedy-club-atlanta", "category": "comedy"}, {"name": "Helium Comedy Club", "neighborhood": "Alpharetta", "address": "3070 Windward Plaza, Alpharetta, GA 30005", "url": "https://atlanta.heliumcomedy.com/"}),
        ({"adapter": "tribe_events", "url": "https://www.civilandhumanrights.org/", "venue": "national-center-for-civil-and-human-rights", "name": "National Center for Civil and Human Rights", "category": "museum", "skip": "^closed|closed (for|christmas|thanksgiving)"}, {"name": "National Center for Civil and Human Rights", "neighborhood": "Downtown", "address": "100 Ivan Allen Jr Blvd NW, Atlanta, GA 30313", "url": "https://www.civilandhumanrights.org/"}),
        ({"adapter": "museum_cards", "label": "carlos museum", "url": "https://carlos.emory.edu/exhibitions", "venue": "michael-c-carlos-museum", "card": "href=\"/exhibition/", "kind": "exhibition"}, {"name": "Michael C. Carlos Museum", "neighborhood": "Emory", "address": "571 S Kilgo Cir, Atlanta, GA 30322", "url": "https://carlos.emory.edu/"}),
        ({"adapter": "eventbrite_organizer", "url": "https://www.eventbrite.com/o/madlife-stage-studios-23372120571", "venue": "madlife-stage-and-studios", "category": "music"}, {"name": "MadLife Stage & Studios", "neighborhood": "Woodstock", "address": "8722 Main St, Woodstock, GA 30188", "url": "https://www.madlifestageandstudios.com/"}),
        ({"adapter": "month_grid", "url": "https://529atlanta.com/calendar/", "venue": "529", "category": "music"}, {"name": "529", "neighborhood": "East Atlanta Village", "address": "529 Flat Shoals Ave SE, Atlanta, GA 30316", "url": "https://529atlanta.com/"}),
        ({"adapter": "squarespace_events", "url": "https://redlightcafe.com/events", "venue": "red-light-cafe"}, {"name": "Red Light Cafe", "neighborhood": "Little Five Points", "address": "437 Moreland Ave NE, Atlanta, GA 30307", "url": "https://redlightcafe.com/"}),
        ({"adapter": "tribe_events", "url": "https://www.punchline.com/", "venue": "the-punchline", "name": "The Punchline", "category": "comedy"}, {"name": "The Punchline", "neighborhood": "Buckhead", "address": "3652 Roswell Rd NE, Atlanta, GA", "url": "https://www.punchline.com/"}),
        ({"adapter": "tribe_events", "url": "https://www.wholeworldtheatre.com/", "venue": "whole-world-improv-theatre", "name": "Whole World Improv Theatre", "category": "comedy"}, {"name": "Whole World Improv Theatre", "neighborhood": "Midtown", "address": "1216 Spring St NW, Atlanta, GA 30309", "url": "https://www.wholeworldtheatre.com/"}),
        ({"adapter": "tribe_events", "url": "https://laughingskulllounge.com/", "venue": "laughing-skull-lounge", "name": "Laughing Skull Lounge", "category": "comedy"}, {"name": "Laughing Skull Lounge", "neighborhood": "Midtown", "address": "878 Peachtree St NE, Atlanta, GA 30309", "url": "https://laughingskulllounge.com/"}),
        ({"adapter": "ical_feed", "url": "https://awsapi.citywinery.com/feeds/Atlanta/events.ics", "venue": "city-winery-atlanta", "label": "city winery", "skip": "winery tour|wine tasting|wine class|blending|brunch|private"}, {"name": "City Winery Atlanta", "neighborhood": "Old Fourth Ward", "address": "650 North Ave NE, Atlanta, GA 30308", "url": "https://citywinery.com/atlanta"}),
    ],
    "austin": [
        ({'adapter': 'tickettailor_box_office', 'url': 'https://www.tickettailor.com/events/thefaroutloungestage', 'venue': 'far-out-lounge', 'category': 'music'}, {'name': 'The Far Out Lounge & Stage', 'neighborhood': 'South Congress', 'address': '8504 S Congress Ave, Austin, TX 78745', 'url': 'https://www.thefaroutaustin.com'}),
        ({'adapter': 'brownbear_calendar', 'url': 'https://www.brownbearsw.com/cal/sahara', 'venue': 'sahara-lounge', 'category': 'music', 'skip': '\\bhold\\b|rehearsal|booking|emailed|private'}, {'name': 'Sahara Lounge', 'neighborhood': 'East Austin', 'address': '1413 Webberville Rd, Austin, TX 78721', 'url': 'https://www.saharalounge.com'}),
        ({'adapter': 'prekindle', 'url': 'https://www.prekindle.com/events/devils-backbone-tavern', 'venue': 'devils-backbone-tavern', 'category': 'music'}, {'name': "Devil's Backbone Tavern", 'neighborhood': 'Fischer', 'address': '4041 FM 32, Fischer, TX 78623', 'url': 'https://www.devilsbackbonetavern.com'}),
        ({'adapter': 'event_pages', 'label': 'cheatham street', 'url': 'https://www.cheathamstreet.com/calendar', 'link': 'https://www\\.eventbrite\\.com/e/[^"]+', 'venue': 'cheatham-street', 'category': 'music', 'limit': 30}, {'name': 'Cheatham Street Warehouse', 'neighborhood': 'San Marcos', 'address': '119 Cheatham St, San Marcos, TX 78666', 'url': 'https://www.cheathamstreet.com'}),
        ({"adapter": "rockhouse", "url": "https://kingdomnightclub.com/", "venue": "kingdom-nightclub", "category": "music"}, {"name": "Kingdom Nightclub", "neighborhood": "Downtown", "address": "505 E 7th St, Austin, TX 78701", "url": "https://kingdomnightclub.com/"}),
        ({"adapter": "tribe_events", "url": "https://gueros.com", "name": "Guero's Taco Bar", "venue": "gueros-taco-bar", "category": "music", "skip": "closed"}, {"name": "Guero's Taco Bar", "neighborhood": "South Congress", "address": "1412 S Congress Ave, Austin, TX 78704", "url": "https://gueros.com/"}),
        ({"adapter": "ical_feed", "url": "https://calendar.google.com/calendar/ical/nwdbooking%40gmail.com/public/basic.ics", "venue": "neworldeli", "category": "music", "title_times": True, "skip": "closed for|^closed"}, {"name": "NeWorlDeli", "neighborhood": "Hyde Park", "address": "4101 Guadalupe St, Austin, TX 78751", "url": "https://neworldeli.com/music"}),
        ({"adapter": "tribe_events", "url": "https://carousellounge.com", "name": "Carousel Lounge", "venue": "carousel-lounge", "category": "music"}, {"name": "Carousel Lounge", "neighborhood": "Windsor Park", "address": "1110 E 52nd St, Austin, TX 78723", "url": "https://carousellounge.com/"}),
        ({"adapter": "prekindle", "url": "https://www.prekindle.com/events/hole-in-the-wall", "venue": "hole-in-the-wall"}, {"name": "Hole in the Wall", "neighborhood": "West Campus", "address": "2538 Guadalupe St, Austin, TX 78705", "url": "https://www.theholeinthewallaustin.com/"}),
        ({"adapter": "timely_pages", "slug": "r5bk3h1a", "url": "https://events.timely.fun/r5bk3h1a/", "days": 60, "venue": "c-boys-heart-and-soul", "category": "music", "skip": "private party|is closed|^closed"}, {"name": "C-Boy's Heart & Soul", "neighborhood": "South Congress", "address": "2008 S Congress Ave, Austin, TX 78704", "url": "https://www.cboys.com/"}),
        ({"adapter": "timely_pages", "slug": "74avt53i", "url": "https://events.timely.fun/74avt53i/", "days": 45, "venue": "continental-club", "rooms": {"^the continental club": "continental-club", "gallery": ["continental-gallery", {"name": "Continental Gallery", "neighborhood": "South Congress", "address": "1315 S Congress Ave, Austin, TX 78704", "url": "https://www.continentalclub.com/gallery"}]}, "category": "music", "skip": "private party|is closed|^closed"}, {"name": "Continental Club", "neighborhood": "South Congress", "address": "1315 S Congress Ave, Austin, TX 78704", "url": "https://www.continentalclub.com/austin"}),
        ({"adapter": "turntable", "url": "https://monks-jazz.turntabletickets.com", "venue": "monks-jazz-club", "category": "music"}, {"name": "Monks Jazz Club", "neighborhood": "St. Elmo", "address": "310 E St Elmo Rd, Austin, TX 78745", "url": "https://www.monksjazz.com/"}),
        ({"adapter": "tribe_events", "url": "https://www.bucksbackyard.com", "name": "Buck's Backyard", "venue": "bucks-backyard"}, {"name": "Buck's Backyard", "neighborhood": "Buda", "address": "1750 FM 1626, Buda, TX 78610", "url": "https://www.bucksbackyard.com/"}),
        ({"adapter": "wix_events", "url": "https://www.thelostwell.com/events", "venue": "the-lost-well", "skip": "\\$\\d+ drafts|happy hour"}, {"name": "The Lost Well", "neighborhood": "East Austin", "address": "2424 Webberville Rd, Austin, TX 78702", "url": "https://www.thelostwell.com/"}),
        ({"adapter": "vbotickets", "site_id": "DC104661-12C5-4CD9-AEEA-2C1872FAB646", "url": "https://www.esthersfollies.com/tickets", "days": 75, "venue": "esthers-follies", "category": "comedy"}, {"name": "Esther's Follies", "neighborhood": "Sixth Street", "address": "525 E 6th St, Austin, TX 78701", "url": "https://www.esthersfollies.com"}),
        ({"adapter": "tnew", "url": "https://tickets.zachtheater.org", "days": 120, "venue": "zach-theatre", "category": "theater", "skip": "\\bgrades?\\b|\\bclass(es)?\\b|\\bcamps?\\b"}, {"name": "ZACH Theatre", "neighborhood": "Zilker", "address": "202 S Lamar Blvd, Austin, TX 78704", "url": "https://www.zachtheater.org"}),
        ({"adapter": "styled_calendar", "calendar": "mtiBRzyF311T1YV2cKMr", "url": "https://vortexrep.org/calendar", "ticket_url": "https://the-vortex.my.salesforce-sites.com/ticket/#/", "days": 90, "venue": "the-vortex", "category": "theater", "skip": "trivia|wine wednesday|open mic|book ?club|^closed", "title_categories": [["bluegrass|nu metal|\\bband\\b|concert", "music"]]}, {"name": "The Vortex", "neighborhood": "Cherrywood", "address": "2307 Manor Rd, Austin, TX 78722", "url": "https://vortexrep.org"}),
        ({"adapter": "universe_host", "user": "6830d9cceb0c310001f3e7f8", "url": "https://www.hydeparktheatre.org/", "venue": "hyde-park-theatre", "category": "theater"}, {"name": "Hyde Park Theatre", "neighborhood": "Hyde Park", "address": "511 W 43rd St, Austin, TX 78751", "url": "https://www.hydeparktheatre.org"}),
        ({"adapter": "thundertix", "url": "https://gft.thundertix.com", "follow": True, "venue": "ground-floor-theatre", "category": "theater"}, {"name": "Ground Floor Theatre", "neighborhood": "East Austin", "address": "979 Springdale Rd, Austin, TX 78702", "url": "https://www.groundfloortheatre.org"}),
        ({"adapter": "prekindle", "url": "https://www.prekindle.com/events/meanwhile-brewing-co", "venue": "meanwhile-brewing", "category": "music", "skip": "trivia|flea|market|sip & paint|craft night|adjusted hours|drive|donation|toy", "title_categories": [["movie", "film"]]}, {"name": "Meanwhile Brewing", "neighborhood": "Montopolis", "address": "3901 Promontory Point Dr, Austin, TX 78744", "url": "https://www.meanwhilebeer.com"}),
        ({"adapter": "juicebox_programs", "url": "https://blantonmuseum.org", "venue": "blanton-museum-of-art", "category": "museum", "skip": "\\btours?\\b|visita|museum (closed|closing|open)|senior social|family art|gala|member", "title_categories": [["sound break", "music"]]}, {"name": "Blanton Museum of Art", "neighborhood": "UT Campus", "address": "200 E Martin Luther King Jr Blvd, Austin, TX 78712", "url": "https://blantonmuseum.org"}),
        ({"adapter": "bullock_calendar", "url": "https://www.thestoryoftexas.com/calendar/?_post_type_filter=event", "venue": "bullock-texas-state-history-museum", "category": "museum", "skip": "little texans|homeschool|free first sunday|member"}, {"name": "Bullock Texas State History Museum", "neighborhood": "Downtown", "address": "1800 N Congress Ave, Austin, TX 78701", "url": "https://www.thestoryoftexas.com"}),
        ({"adapter": "tribe_events", "url": "https://gruenehall.com", "name": "Gruene Hall", "venue": "gruene-hall"}, {"name": "Gruene Hall", "neighborhood": "New Braunfels", "address": "1281 Gruene Rd, New Braunfels, TX 78130", "url": "https://gruenehall.com/"}),
    ],
    "baltimore": [
        ({'adapter': 'tribe_events', 'label': 'creative alliance', 'url': 'https://creativealliance.org', 'venue': 'creative-alliance', 'skip': '\\bclass(es)?\\b|meeting|youth|famil|drop-in|workshop|yoyo|stitch night|intro to|exhibit'}, {'name': 'Creative Alliance', 'neighborhood': 'Highlandtown', 'address': '3134 Eastern Ave, Baltimore, MD 21224', 'url': 'https://creativealliance.org/'}),
        ({'adapter': 'tnew', 'url': 'https://my.bsomusic.org', 'venue': 'meyerhoff-symphony-hall', 'place': 'Meyerhoff', 'days': 240, 'category': 'music', 'skip': 'speakers series|midweeks'}, {'name': 'Joseph Meyerhoff Symphony Hall', 'neighborhood': 'Mount Vernon', 'address': '1212 Cathedral St, Baltimore, MD 21201', 'url': 'https://www.bsomusic.org/'}),
        ({'adapter': 'wix_event_data', 'url': 'https://lemondo.org/', 'venue': 'le-mondo', 'prefixes': {'MUSIC': 'music', 'DJ': 'party', 'PARTY': 'party', 'THEAT': 'theater', 'PERFORM': 'theater', 'COMED': 'comedy', 'FILM': 'film'}, 'skip': 'karaoke|art therapy|workshop'}, {'name': 'Le Mondo', 'neighborhood': 'Bromo Arts District', 'address': '406 N Howard St, Baltimore, MD 21201', 'url': 'https://www.lemondo.org/'}),
        ({'adapter': 'rockhouse', 'url': 'https://therechermd.com/events/', 'venue': 'the-recher'}, {'name': 'The Recher', 'neighborhood': 'Towson', 'address': '512 York Rd, Towson, MD 21204', 'url': 'https://therechermd.com/'}),
        ({'adapter': 'rockhouse', 'url': 'https://theottobar.com/calendar/', 'venue': 'ottobar', 'category': 'music', 'skip': '^@$|art opening|trivia|karaoke|flea market|game night|art fight|industry night|2 night package|-lesque'}, {'name': 'Ottobar', 'neighborhood': 'Remington', 'address': '2549 N Howard St, Baltimore, MD 21218', 'url': 'https://theottobar.com/'}),
        ({'adapter': 'tribe_events', 'url': 'https://catseyepub.com', 'venue': 'cat-s-eye-pub', 'name': "Cat's Eye Pub", 'category': 'music', 'skip': 'closed'}, {'name': "Cat's Eye Pub", 'neighborhood': 'Fells Point', 'address': '1730 Thames St, Baltimore, MD 21231', 'url': 'https://catseyepub.com/'}),
        ({"adapter": "nightjar_cinema", "url": "https://www.baltimorecomedy.com/calendar", "venue": "baltimore-comedy-factory", "category": "comedy"}, {"name": "Baltimore Comedy Factory", "neighborhood": "Canton", "address": "5625 O'Donnell St, Baltimore, MD 21224", "url": "https://www.baltimorecomedy.com/"}),
        ({"adapter": "museum_cards", "label": "lewis museum", "url": "https://www.lewismuseum.org/exhibition/", "venue": "reginald-f-lewis-museum", "card": "href=\"https://www.lewismuseum.org/exhibition/", "kind": "exhibition"}, {"name": "Reginald F. Lewis Museum", "neighborhood": "Jonestown", "address": "830 E Pratt St, Baltimore, MD 21202", "url": "https://www.lewismuseum.org/"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["the-worthington-92887"], "venue": "the-worthington"}, {"name": "The Worthington", "neighborhood": "Baltimore", "address": "2900 O'donnell Street, Baltimore, Maryland 21224", "url": "https://dice.fm/venue/the-worthington-92887"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["metro-baltimore-xaya"], "venue": "metro-baltimore"}, {"name": "Metro Baltimore", "neighborhood": "Baltimore", "address": "1700 North Charles Street, Baltimore, Maryland 21201", "url": "https://dice.fm/venue/metro-baltimore-xaya"}),
        ({"adapter": "live_nation", "url": "https://www.the8x10.com/", "venue": "the-8x10"}, {"name": "The 8x10", "neighborhood": "Federal Hill", "address": "10 E Cross St, Baltimore, MD 21230", "url": "https://www.the8x10.com/"}),
        ({"adapter": "live_nation", "url": "https://www.magoobys.com/", "category": "comedy", "venue": "magoobys-joke-house"}, {"name": "Magooby's Joke House", "neighborhood": "Timonium", "address": "9603 Deereco Rd, Timonium, MD 21093", "url": "https://www.magoobysjokehouse.com/"}),
    ],
    "boston": [
        ({'adapter': 'alamo', 'label': 'alamo boston', 'category': 'film', 'url': 'https://drafthouse.com/s/mother/v2/schedule/market/boston', 'site': 'https://drafthouse.com/boston', 'venue': 'alamo-seaport'}, {'name': 'Alamo Drafthouse Seaport', 'neighborhood': 'Seaport', 'address': '60 Seaport Blvd, Boston, MA 02210', 'url': 'https://drafthouse.com/boston'}),
        ({'adapter': 'event_pages', 'label': 'brattle theatre', 'url': 'https://brattlefilm.org/', 'link': 'https://brattlefilm.org/movies/[^\\"/]+/', 'local_time': True, 'venue': 'brattle-theatre', 'category': 'film', 'trim': '\\s+-\\s+\\d{1,2}/\\d{1,2}/\\d{2}\\s+@.*$'}, {'name': 'Brattle Theatre', 'neighborhood': 'Harvard Square', 'address': '40 Brattle St, Cambridge, MA 02138', 'url': 'https://brattlefilm.org/'}),
        ({'adapter': 'event_pages', 'label': 'brattle theatre coming soon', 'url': 'https://brattlefilm.org/coming-soon/', 'link': 'https://brattlefilm.org/movies/[^\\"/]+/', 'local_time': True, 'venue': 'brattle-theatre', 'category': 'film', 'trim': '\\s+-\\s+\\d{1,2}/\\d{1,2}/\\d{2}\\s+@.*$', 'limit': 80}, {'name': 'Brattle Theatre', 'neighborhood': 'Harvard Square', 'address': '40 Brattle St, Cambridge, MA 02138', 'url': 'https://brattlefilm.org/'}),
        ({'adapter': 'plough_calendar', 'url': 'https://calendar.ploughandstars.com/events/calendar', 'venue': 'plough-and-stars', 'category': 'music', 'skip': 'trivia|philosophy night|^christmas eve$|^merry christmas|^happy new year|^closed'}, {'name': 'The Plough and Stars', 'neighborhood': 'Central Square', 'address': '912 Massachusetts Ave, Cambridge, MA 02139', 'url': 'https://www.ploughandstars.com'}),
        ({'adapter': 'webflow_shows', 'url': 'https://www.taffetamusic.com/shows', 'venue': 'taffeta-music-hall', 'card': 'ec-col-item', 'title': 'title', 'category': 'music', 'skip': '^candlelight'}, {'name': 'Taffeta Music Hall', 'neighborhood': 'Lowell', 'address': '122 Western Ave, Lowell, MA 01851', 'url': 'https://www.taffetamusic.com'}),
        ({'adapter': 'tribe_events', 'url': 'https://www.therockwell.org', 'venue': 'the-rockwell', 'name': 'The Rockwell', 'skip': 'class|workshop|intensive', 'category_map': [['standup|comedy', 'comedy'], ['theater|staged reading|dance|circus', 'theater'], ['music|cabaret|drag', 'music']]}, {'name': 'The Rockwell', 'neighborhood': 'Davis Square, Somerville', 'address': '255 Elm St, Somerville, MA 02144', 'url': 'https://www.therockwell.org/'}),
        ({'adapter': 'seatengine_storefront', 'url': 'https://www.thecomedystudio.com', 'venue': 'the-comedy-studio', 'category': 'comedy', 'skip': 'open[- ]?mic'}, {'name': 'The Comedy Studio', 'neighborhood': 'Harvard Square, Cambridge', 'address': '5 John F. Kennedy St, Cambridge, MA 02138', 'url': 'https://www.thecomedystudio.com/'}),
        ({'adapter': 'passim', 'url': 'https://www.passim.org/live-music/', 'venue': 'club-passim', 'venue_code': 'a0T6A000000zOSEUA2', 'category': 'music'}, {'name': 'Club Passim', 'neighborhood': 'Harvard Square, Cambridge', 'address': '47 Palmer St, Cambridge, MA 02138', 'url': 'https://www.passim.org/'}),
        ({'adapter': 'greek', 'url': 'https://lizardloungeclub.com/calendar/', 'venue': 'lizard-lounge', 'category': 'music', 'title_categories': [['poetry', 'other']]}, {'name': 'Lizard Lounge', 'neighborhood': 'Cambridge', 'address': '1667 Massachusetts Ave, Cambridge, MA 02138', 'url': 'https://lizardloungeclub.com/'}),
        ({'adapter': 'heading_cards', 'url': 'https://obrienspubboston.com/', 'venue': 'obrien-s-pub', 'card': 'post-table-column-1 ', 'heading': 'h4', 'category': 'music', 'title_categories': [['\\bdrag\\b', 'party']], 'skip': 'merch alert'}, {'name': "O'Brien's Pub", 'neighborhood': 'Allston', 'address': '3 Harvard Ave, Allston, MA 02134', 'url': 'https://obrienspubboston.com/'}),
        ({"adapter": "museum_cards", "label": "mit list programs", "url": "https://listart.mit.edu/calendar", "venue": "mit-list-visual-arts-center", "card": "href=\"/calendar/"}, {"name": "MIT List Visual Arts Center", "neighborhood": "Cambridge", "address": "20 Ames St, Cambridge, MA 02142", "url": "https://listart.mit.edu/"}),
        ({"adapter": "museum_cards", "label": "mit list exhibitions", "url": "https://listart.mit.edu/exhibitions", "venue": "mit-list-visual-arts-center", "card": "href=\"/exhibitions/", "kind": "exhibition"}, {"name": "MIT List Visual Arts Center", "neighborhood": "Cambridge", "address": "20 Ames St, Cambridge, MA 02142", "url": "https://listart.mit.edu/"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["underbones-92dq6"], "venue": "underbones"}, {"name": "Underbones", "neighborhood": "Somerville", "address": "55 Chester Street, Somerville, Massachusetts 02144", "url": "https://dice.fm/venue/underbones-92dq6"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["deep-cuts-nd6q"], "venue": "deep-cuts"}, {"name": "Deep Cuts", "neighborhood": "Medford", "address": "21 Main Street, Medford, Massachusetts 02155", "url": "https://dice.fm/venue/deep-cuts-nd6q"}),
        ({"adapter": "squarespace_events", "url": "https://www.thewordbarn.com/events", "venue": "the-word-barn"}, {"name": "The Word Barn", "neighborhood": "Exeter, NH", "address": "66 Newfields Rd, Exeter, NH 03833", "url": "https://www.thewordbarn.com/"}),
        ({"adapter": "rockhouse", "url": "https://spirecenter.org/events/", "venue": "spire-center"}, {"name": "Spire Center for Performing Arts", "neighborhood": "Plymouth", "address": "25 1/2 Court St, Plymouth, MA 02360", "url": "https://spirecenter.org/"}),
        ({"adapter": "ical_feed", "url": "https://awsapi.citywinery.com/feeds/Boston/events.ics", "venue": "city-winery-boston", "label": "city winery", "skip": "winery tour|wine tasting|wine class|blending|brunch|private"}, {"name": "City Winery Boston", "neighborhood": "West End", "address": "80 Beverly St, Boston, MA 02114", "url": "https://citywinery.com/boston"}),
    ],
    "charlotte": [
        ({'adapter': 'event_pages', 'label': 'independent picture house', 'url': 'https://independentpicturehouse.org/', 'link': 'https://independentpicturehouse.org/movies/[^\\"/]+/', 'local_time': True, 'venue': 'independent-picture-house', 'category': 'film', 'trim': '\\s+-\\s+\\d{1,2}/\\d{1,2}/\\d{2}\\s+@.*$'}, {'name': 'Independent Picture House', 'neighborhood': 'NoDa', 'address': '4237 Raleigh St, Charlotte, NC 28213', 'url': 'https://independentpicturehouse.org/'}),
        ({'adapter': 'event_pages', 'label': 'independent picture house upcoming', 'url': 'https://independentpicturehouse.org/upcoming-films/', 'link': 'https://independentpicturehouse.org/movies/[^\\"/]+/', 'local_time': True, 'venue': 'independent-picture-house', 'category': 'film', 'trim': '\\s+-\\s+\\d{1,2}/\\d{1,2}/\\d{2}\\s+@.*$'}, None),
        ({'adapter': 'squarespace_events', 'url': 'https://www.triocharlotte.com/events', 'venue': 'trio-charlotte', 'category': 'party'}, {'name': 'Trio', 'neighborhood': 'South End', 'address': '1513 S Mint St, Charlotte, NC 28203', 'url': 'https://www.triocharlotte.com/'}),
        ({'adapter': 'eventbrite_organizer', 'url': 'https://www.eventbrite.com/o/the-evening-muse-25241916157', 'venue': 'the-evening-muse', 'category': 'music', 'skip': 'open mic', 'trim': '\\s*-\\s*SOLD OUT\\s*$', 'fill_only': True}, {'name': 'The Evening Muse', 'neighborhood': 'NoDa', 'address': '3227 N Davidson St, Charlotte, NC 28205', 'url': 'https://www.eveningmuse.com/'}),
        ({'adapter': 'heading_cards', 'url': 'https://visulite.com/', 'venue': 'visulite-theatre', 'card': '<div class="show-id"', 'drop': 'Doors open at [^/]*/', 'category': 'music', 'skip': 'school of rock'}, {'name': 'Visulite Theatre', 'neighborhood': 'Elizabeth', 'address': '1615 Elizabeth Ave, Charlotte, NC 28204', 'url': 'https://visulite.com/'}),
        ({'adapter': 'rockhouse', 'url': 'https://amossouthend.com/', 'venue': 'amos-southend', 'category': 'music'}, {'name': "Amos' Southend", 'neighborhood': 'South End', 'address': '1423 S Tryon St, Charlotte, NC 28203', 'url': 'https://amossouthend.com/'}),
        ({'adapter': 'tribe_events', 'url': 'https://starlighton22nd.com', 'venue': 'starlight-on-22nd', 'name': 'Starlight on 22nd', 'category': 'music', 'skip': 'closed|private|karaoke|open mic|speed dat|indivisible|trope|book|anime|otaku|awards|bday|clowns|egg nog|\\(hold\\)|hold\\)|burlesque'}, {'name': 'Starlight on 22nd', 'neighborhood': 'NoDa', 'address': '422 E 22nd St, Charlotte, NC 28206', 'url': 'https://starlighton22nd.com/'}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["the-music-yard-6o97"], "venue": "the-music-yard"}, {"name": "The Music Yard", "neighborhood": "Charlotte", "address": "2433 South Boulevard, Charlotte, North Carolina 28203", "url": "https://dice.fm/venue/the-music-yard-6o97"}),
        ({"adapter": "live_nation", "url": "https://www.cltcomedyzone.com/", "category": "comedy", "venue": "the-comedy-zone"}, {"name": "The Comedy Zone", "neighborhood": "NC Music Factory", "address": "900 NC Music Factory Blvd, Charlotte, NC 28206", "url": "https://www.cltcomedyzone.com/"}),
        ({"adapter": "tribe_events", "url": "https://www.petrasbar.com", "name": "Petra's", "venue": "petras", "skip": "karaoke"}, {"name": "Petra's", "neighborhood": "Plaza Midwood", "address": "1919 Commonwealth Ave, Charlotte, NC 28205", "url": "https://www.petrasbar.com/"}),
        ({"adapter": "squarespace_events", "url": "https://themilestone.club/calendar", "venue": "the-milestone"}, {"name": "The Milestone Club", "neighborhood": "West Charlotte", "address": "3400 Tuckaseegee Rd, Charlotte, NC 28208", "url": "https://themilestone.club/"}),
    ],
    "chicago": [
        ({'adapter': 'prekindle', 'url': 'https://www.prekindle.com/events/rogue-barrister-productions', 'venue': 'law-office-pub', 'category': 'music', 'title_categories': [['silent disco', 'party']], 'skip': 'open mic|trivia|karaoke|bingo'}, {'name': 'The Law Office Pub & Music Hall', 'neighborhood': 'Yorkville', 'address': '226 S Bridge St, Yorkville, IL 60560', 'url': 'https://lawofficepub.com/'}),
        ({'adapter': 'alamo', 'label': 'alamo chicago', 'category': 'film', 'url': 'https://drafthouse.com/s/mother/v2/schedule/market/chicago', 'site': 'https://drafthouse.com/chicago', 'venue': 'alamo-wrigleyville'}, {'name': 'Alamo Drafthouse Wrigleyville', 'neighborhood': 'Wrigleyville', 'address': '3519 N Clark St, Chicago, IL 60657', 'url': 'https://drafthouse.com/chicago'}),
        ({'adapter': 'gcal_link_calendar', 'label': 'green mill', 'url': 'https://greenmilljazz.com/calendar/', 'venue': 'green-mill', 'category': 'music', 'uncaps': True, 'skip': '^closed\\b|jam session'}, {'name': 'Green Mill', 'neighborhood': 'Uptown', 'address': '4802 N Broadway, Chicago, IL 60640', 'url': 'https://greenmilljazz.com/'}),
        ({'adapter': 'event_pages', 'url': 'https://www.wintersjazzclub.com/', 'link': 'https://www\\.wintersjazzclub\\.com/events?/[^"]+', 'limit': 80, 'delay': 0.5, 'venue_map': {'.': 'winters-jazz-club'}, 'venue': 'winters-jazz-club', 'category': 'music'}, {'name': "Winter's Jazz Club", 'neighborhood': 'Streeterville', 'address': '465 N McClurg Ct, Chicago, IL 60611', 'url': 'https://www.wintersjazzclub.com/'}),
        ({"adapter": "tribe_events", "url": "https://www.dusablemuseum.org/", "venue": "dusable-black-history-museum", "name": "DuSable Black History Museum", "category": "museum", "skip": "\\btours?\\b|class\\b|classes|workshop|camp\\b|members?\\b|story ?time|toddler|homeschool|sensory|yoga|rental|field trip|birthday|educator|drop-in|family day|kids?\\b|preschool|meditation|virtual|online|closed|gala|donor|volunteer|teen"}, {"name": "DuSable Black History Museum", "neighborhood": "Hyde Park", "address": "740 E 56th Pl, Chicago, IL 60637", "url": "https://www.dusablemuseum.org/"}),
        ({"adapter": "rockhouse", "url": "https://rosemont.zanies.com/", "venue": "zanies-comedy-club-rosemont", "category": "comedy"}, {"name": "Zanies Rosemont", "neighborhood": "Rosemont", "address": "5437 Park Pl, Rosemont, IL 60018", "url": "https://rosemont.zanies.com/"}),
        ({"adapter": "laugh_factory", "url": "https://www.laughfactory.com/chicago", "venue": "laugh-factory-chicago", "category": "comedy"}, {"name": "Laugh Factory Chicago", "neighborhood": "Lakeview", "address": "3175 N Broadway, Chicago, IL 60657", "url": "https://www.laughfactory.com/chicago"}),
        ({"adapter": "rockhouse", "url": "https://chicago.zanies.com/", "venue": "zanies-comedy-club-chicago", "category": "comedy"}, {"name": "Zanies Comedy Club", "neighborhood": "Old Town", "address": "1548 N Wells St, Chicago, IL 60610", "url": "https://chicago.zanies.com/"}),
        ({"adapter": "museum_cards", "label": "mca programs", "url": "https://mcachicago.org/events/", "venue": "mca-chicago", "card": "o-list-card__title", "title": "<a[^>]*>(.*?)</a>"}, {"name": "Museum of Contemporary Art Chicago", "neighborhood": "Streeterville", "address": "220 E Chicago Ave, Chicago, IL 60611", "url": "https://mcachicago.org/"}),
        ({"adapter": "museum_cards", "label": "smart museum", "url": "https://smartmuseum.uchicago.edu/exhibitions/", "venue": "smart-museum-of-art", "card": "href=\"https://smartmuseum.uchicago.edu/exhibitions/", "kind": "exhibition", "title": "Learn more about ([^\"<]+)"}, {"name": "Smart Museum of Art", "neighborhood": "Hyde Park", "address": "5550 S Greenwood Ave, Chicago, IL 60637", "url": "https://smartmuseum.uchicago.edu/"}),
        ({"adapter": "tessera", "url": "https://lh-st.com/", "venue": "lincoln-hall", "rooms": "lincoln hall", "category": "music"}, {"name": "Lincoln Hall", "neighborhood": "Lincoln Park", "address": "2424 N Lincoln Ave, Chicago, IL 60614", "url": "https://lh-st.com/"}),
        ({"adapter": "tessera", "url": "https://lh-st.com/", "venue": "schubas", "rooms": "schubas", "category": "music"}, {"name": "Schubas", "neighborhood": "Lakeview", "address": "3159 N Southport Ave, Chicago, IL 60657", "url": "https://lh-st.com/"}),
        ({"adapter": "rockhouse", "url": "https://smartbarchicago.com/", "venue": "smartbar", "category": "music"}, {"name": "Smartbar", "neighborhood": "Wrigleyville", "address": "3730 N Clark St, Chicago, IL 60613", "url": "https://smartbarchicago.com/"}),
        ({"adapter": "rockhouse", "url": "https://gmantavern.com/", "venue": "gman-tavern", "category": "music"}, {"name": "Gman Tavern", "neighborhood": "Wrigleyville", "address": "3740 N Clark St, Chicago, IL 60613", "url": "https://gmantavern.com/"}),
        ({"adapter": "rockhouse", "url": "https://buddyguy.com/", "venue": "buddy-guys-legends", "category": "music", "skip": "closed|private"}, {"name": "Buddy Guy's Legends", "neighborhood": "South Loop", "address": "700 S Wabash Ave, Chicago, IL 60605", "url": "https://buddyguy.com/"}),
        ({"adapter": "webflow_shows", "url": "https://app.opendate.io/v/9b0e6bf4-83b5-4058-86c3-84c1781f75e1?layout=iframe", "venue": "coles-bar", "card": "confirm-card", "heading": "strong", "link": "app\\.opendate\\.io/e/", "skip": "trivia|bingo|karaoke"}, {"name": "Cole's Bar", "neighborhood": "Logan Square", "address": "2338 N Milwaukee Ave, Chicago, IL 60647", "url": "https://www.colesbarchicago.com/"}),
        ({"adapter": "seatengine", "url": "https://riddlescomedy.seatengine.com/events", "venue": "riddles-comedy-club", "category": "comedy"}, {"name": "Riddles Comedy Club", "neighborhood": "Alsip", "address": "5055 W 111th St, Alsip, IL 60803", "url": "https://riddlescomedy.seatengine.com/"}),
        ({"adapter": "turntable", "url": "https://le-piano.turntabletickets.com", "venue": "le-piano", "category": "music"}, {"name": "Le Piano", "neighborhood": "Rogers Park", "address": "6970 N Glenwood Ave, Chicago, IL 60626", "url": "https://www.lepianochicago.com/"}),
        ({"adapter": "webflow_shows", "url": "https://www.hideoutchicago.com/shows", "venue": "hideout", "card": "uui-layout88_item w-dyn-item", "title": "uui-heading-xxsmall-2"}, {"name": "Hideout", "neighborhood": "Goose Island", "address": "1354 W Wabansia Ave, Chicago, IL 60642", "url": "https://www.hideoutchicago.com/"}),
        ({"adapter": "live_nation", "url": "https://www.rosaslounge.com/", "venue": "rosas-lounge"}, {"name": "Rosa's Lounge", "neighborhood": "Logan Square", "address": "3420 W Armitage Ave, Chicago, IL 60647", "url": "https://www.rosaslounge.com/"}),
        ({"adapter": "squarespace_events", "url": "https://elasticarts.org/events", "venue": "elastic-arts"}, {"name": "Elastic Arts", "neighborhood": "Logan Square", "address": "3429 W Diversey Ave, Chicago, IL 60647", "url": "https://elasticarts.org/"}),
        ({"adapter": "ical_feed", "url": "https://awsapi.citywinery.com/feeds/Chicago/events.ics", "venue": "city-winery-chicago", "label": "city winery", "skip": "winery tour|wine tasting|wine class|blending|brunch|private"}, {"name": "City Winery Chicago", "neighborhood": "West Loop", "address": "1200 W Randolph St, Chicago, IL 60607", "url": "https://citywinery.com/chicago"}),
        ({"adapter": "martyrs_calendar", "url": "https://martyrslive.com/calendar", "venue": "martyrs", "category": "music"}, {"name": "Martyrs'", "neighborhood": "North Center", "address": "3855 N Lincoln Ave, Chicago, IL 60613", "url": "https://martyrslive.com/"}),
        ({"adapter": "astro_shows", "url": "https://www.robertswestside.com/events/", "venue": "roberts-westside", "category": "music", "skip": "watch party|bocce|karaoke|happy hour|open mic|open jam|trivia|preschool|soup & bread|tellers|movie|dj sets|vinyl|all vinyl|market"}, {"name": "Robert's Westside", "neighborhood": "Forest Park", "address": "7321 Madison St, Forest Park, IL 60130", "url": "https://www.robertswestside.com/"}),
        ({"adapter": "squarespace_events", "url": "https://www.uncommonground.com/events-page", "venue": "uncommon-ground", "category": "music", "skip": "open mic"}, {"name": "Uncommon Ground", "neighborhood": "Lakeview", "address": "3800 N Clark St, Chicago, IL 60613", "url": "https://www.uncommonground.com/"}),
    ],
    "cleveland": [
        ({'adapter': 'squarespace_events', 'url': 'https://www.dobama.org/calendar', 'venue': 'dobama-theatre', 'category': 'theater'}, {'name': 'Dobama Theatre', 'neighborhood': 'Cleveland Heights', 'address': '2340 Lee Rd, Cleveland Heights, OH 44118', 'url': 'https://www.dobama.org/'}),
        ({'adapter': 'lucy_grid', 'url': 'https://www.themusicsettlement.org/events', 'venue': 'bop-stop', 'category_class': 'bop-stop', 'category': 'music', 'trim': '\\s*@\\s*BOP STOP\\s*$', 'skip': 'private event|^bop stop closed'}, {'name': 'Bop Stop', 'neighborhood': 'Ohio City', 'address': '2920 Detroit Ave, Cleveland, OH 44113', 'url': 'https://www.themusicsettlement.org/bop-stop'}),
        ({'adapter': 'json_ld_months', 'url': 'https://www.greatlakestheater.org/calendar', 'venue': 'hanna-theatre', 'category': 'theater', 'skip': 'student matinee|christmas carol', 'trim': '\\s*\\(with [^)]*\\)\\s*$'}, {'name': 'Hanna Theatre (Great Lakes Theater)', 'neighborhood': 'Playhouse Square', 'address': '2067 E 14th St, Cleveland, OH 44115', 'url': 'https://www.greatlakestheater.org/'}),
        ({'adapter': 'squarespace_events', 'url': 'https://www.noclasscle.com/events', 'venue': 'no-class', 'category': 'music', 'skip': 'plant sale|private event|^closed'}, {'name': 'No Class', 'neighborhood': 'Cudell', 'address': '11213 Detroit Ave, Cleveland, OH 44102', 'url': 'https://www.noclasscle.com/'}),
        ({'adapter': 'spotapps_events', 'url': 'https://www.treehousecleveland.com/events', 'venue': 'the-treehouse', 'category': 'music'}, {'name': 'The Treehouse', 'neighborhood': 'Tremont', 'address': '820 College Ave, Cleveland, OH 44113', 'url': 'https://www.treehousecleveland.com/'}),
        ({'adapter': 'seatengine', 'url': 'https://v-858360ad-2373-453e-a1f0-533dd92a246c.seatengine-sites.com/events', 'venue': 'hilarities', 'category': 'comedy', 'skip': 'open[- ]?mic', 'fill_only': True}, {'name': 'Hilarities', 'neighborhood': 'Downtown', 'address': '2035 E 4th St, Cleveland, OH 44115', 'url': 'https://www.pickwickandfrolic.com/'}),
        ({'adapter': 'heading_cards', 'url': 'https://www.beachlandballroom.com/shows', 'venue': 'beachland-ballroom', 'card': 'role="listitem" class="uui-layout88_item', 'heading_class': 'class="headliner"', 'drop': 'Doors:</div>\\s*<div[^>]*>[^<]*</div>', 'rooms': {'Beachland Tavern': ['beachland-tavern', {'name': 'Beachland Tavern', 'neighborhood': 'Collinwood', 'address': '15711 Waterloo Rd, Cleveland, OH 44110'}], 'Globe Iron': ['globe-iron', {'name': 'Globe Iron', 'neighborhood': 'Ohio City', 'address': '2325 Elm St, Cleveland, OH 44113'}]}, 'category': 'music', 'skip': 'this way out|brunch|flea|winterloo|bowie-oke|shotgun bowl|latke|mr\\. jeff'}, {'name': 'Beachland Ballroom', 'neighborhood': 'Collinwood', 'address': '15711 Waterloo Rd, Cleveland, OH 44110', 'url': 'https://www.beachlandballroom.com/'}),
        ({'adapter': 'rockhouse', 'url': 'https://kentstage.org/', 'venue': 'the-kent-stage', 'category': 'music', 'skip': 'rocky horror|film|movie'}, {'name': 'The Kent Stage', 'neighborhood': 'Kent', 'address': '175 E Main St, Kent, OH 44240', 'url': 'https://kentstage.org/'}),
        ({"adapter": "museum_cards", "label": "cleveland museum of art", "url": "https://www.clevelandart.org/whats-on/all?page=0&when=Upcoming", "venue": "cleveland-museum-of-art", "card": "href=\"/events/", "title": "class=\"mr-2[^\"]*\">(.*?)</span>", "skip": "tours?$"}, {"name": "Cleveland Museum of Art", "neighborhood": "University Circle", "address": "11150 East Blvd, Cleveland, OH 44106", "url": "https://www.clevelandart.org/"}),
        ({"adapter": "webflow_shows", "url": "https://app.opendate.io/v/happy-dog-1767?layout=iframe", "venue": "happy-dog", "card": "confirm-card", "heading": "strong", "link": "app\\.opendate\\.io/e/", "skip": "trivia|bingo|karaoke"}, {"name": "Happy Dog", "neighborhood": "Gordon Square", "address": "5801 Detroit Ave, Cleveland, OH 44102", "url": "https://www.happydogcleveland.com/"}),
        ({"adapter": "turntable", "url": "https://blu-jazz.turntabletickets.com", "venue": "blu-jazz", "category": "music"}, {"name": "BLU Jazz+", "neighborhood": "Akron", "address": "47 E Market St, Akron, OH 44308", "url": "https://blujazzakron.com/"}),
        ({"adapter": "webflow_shows", "url": "https://musicboxcle.com/schedule/", "venue": "music-box-supper-club", "card": "class=\"event-archive", "heading": "h2", "link": "musicboxcle\\.com/event/", "first_clock": True}, {"name": "Music Box Supper Club", "neighborhood": "The Flats", "address": "1148 Main Ave, Cleveland, OH 44113", "url": "https://musicboxcle.com/"}),
        ({"adapter": "live_nation", "url": "https://www.jillysmusicroom.com/", "venue": "jillys-music-room"}, {"name": "Jilly's Music Room", "neighborhood": "Akron", "address": "111 N Main St, Akron, OH 44308", "url": "https://www.jillysmusicroom.com/"}),
        ({"adapter": "tribe_events", "url": "https://www.wolsteincenter.com", "name": "Wolstein Center", "venue": "wolstein-center", "skip": "commencement|graduation"}, {"name": "Wolstein Center", "neighborhood": "Downtown", "address": "2000 Prospect Ave E, Cleveland, OH 44115", "url": "https://www.wolsteincenter.com/"}),
    ],
    "dallas": [
        ({'adapter': 'alamo', 'label': 'alamo dfw', 'category': 'film', 'url': 'https://drafthouse.com/s/mother/v2/schedule/market/dfw', 'site': 'https://drafthouse.com/dfw', 'venue': 'alamo-cedars', 'cinemas': {'Las Colinas': 'alamo-las-colinas', 'Richardson': 'alamo-richardson', 'Cedars': 'alamo-cedars', 'Lake Highlands': 'alamo-lake-highlands', 'Denton': 'alamo-denton'}}, {'name': 'Alamo Drafthouse Cedars', 'neighborhood': 'The Cedars', 'address': '1005 Botham Jean Blvd, Dallas, TX 75215', 'url': 'https://drafthouse.com/dfw'}),
        ({'adapter': 'eventbrite_organizer', 'url': 'https://www.eventbrite.com/o/itll-do-club-27824480441', 'venue': 'itll-do-club', 'category': 'party'}, {'name': "It'll Do Club", 'neighborhood': 'Deep Ellum', 'address': '4322 Elm St, Dallas, TX 75226', 'url': 'https://www.itlldoclub.com'}),
        ({'adapter': 'eventbrite_organizer', 'url': 'https://www.eventbrite.com/o/86328246043', 'venue': 'alley-music-house', 'category': 'music', 'skip': 'ladies night|karaoke|off key'}, {'name': 'The Alley Music House', 'neighborhood': 'Addison', 'address': '4980 Belt Line Rd, Suite 200, Dallas, TX 75254', 'url': 'https://www.eventbrite.com/o/86328246043'}),
        ({'adapter': 'greek', 'url': 'https://www.dentonharvesthouse.com/calendar', 'venue': 'harvest-house', 'category': 'music', 'skip': 'mahjong|trivia|watch party|karaoke|bingo|^paperback productions$', 'title_categories': [['paperback productions', 'theater']]}, {'name': 'Harvest House', 'neighborhood': 'Denton', 'address': '331 E Hickory St, Denton, TX 76201', 'url': 'https://www.dentonharvesthouse.com'}),
        ({'adapter': 'tribe_events', 'url': 'https://www.truckyard.com', 'params': {'categories': 'tunes'}, 'pages': 6, 'category': 'music', 'skip': 'happy hour|^trucks$', 'label': 'truck yard', 'places': {'Truck Yard Dallas': ['truck-yard-dallas', {'name': 'Truck Yard Dallas', 'neighborhood': 'Lower Greenville', 'address': '5624 Sears St, Dallas, TX 75206', 'url': 'https://www.truckyard.com'}], 'Truck Yard Fort Worth': ['truck-yard-fort-worth', {'name': 'Truck Yard Fort Worth', 'neighborhood': 'Alliance', 'address': '3101 Prairie Vista Dr, Fort Worth, TX 76177', 'url': 'https://www.truckyard.com'}], 'Truck Yard Richardson': ['truck-yard-richardson', {'name': 'Truck Yard Richardson', 'neighborhood': 'Richardson', 'address': '740 S Central Expy, Richardson, TX 75080', 'url': 'https://www.truckyard.com'}], 'Truck Yard The Colony': ['truck-yard-the-colony', {'name': 'Truck Yard The Colony', 'neighborhood': 'The Colony', 'address': '5959 Grove Ln, The Colony, TX 75056', 'url': 'https://www.truckyard.com'}]}}, None),
        ({'adapter': 'prekindle', 'url': 'https://www.prekindle.com/events/granada-theater', 'venue': 'granada-theater', 'category': 'music', 'skip': 'garofalo|melissa rauch|hofstetter'}, {'name': 'Granada Theater', 'neighborhood': 'Lower Greenville', 'address': '3524 Greenville Ave, Dallas, TX 75206', 'url': 'https://www.granadatheater.com/'}),
        ({'adapter': 'prekindle', 'url': 'https://www.prekindle.com/events/trees', 'venue': 'trees', 'category': 'music', 'fill_only': True}, {'name': 'Trees', 'neighborhood': 'Deep Ellum', 'address': '2709 Elm St, Dallas, TX 75226', 'url': 'https://treesdallas.com/'}),
        ({'adapter': 'prekindle', 'url': 'https://www.prekindle.com/events/danssilverleaf', 'venue': 'dan-s-silverleaf', 'category': 'music', 'trim': "\\s*-\\s*Live at Dan's Silverleaf\\s*$", 'skip': 'open mic'}, {'name': "Dan's Silverleaf", 'neighborhood': 'Denton', 'address': '103 Industrial St, Denton, TX 76201', 'url': 'https://danssilverleaf.com/'}),
        ({'adapter': 'seetickets_list', 'url': 'https://tulipsftw.com/calendar/', 'venue': 'tulips-ftw', 'category': 'music'}, {'name': 'Tulips FTW', 'neighborhood': 'Near Southside, Fort Worth', 'address': '112 St Louis Ave, Fort Worth, TX 76104', 'url': 'https://tulipsftw.com/'}),
        ({"adapter": "tribe_events", "url": "https://meadowsmuseumdallas.org/", "venue": "meadows-museum", "name": "Meadows Museum", "category": "museum", "skip": "tour|member|sensory|children"}, {"name": "Meadows Museum", "neighborhood": "University Park", "address": "5900 Bishop Blvd, Dallas, TX 75205", "url": "https://meadowsmuseumdallas.org/"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["shyboy-hi-fi-oeobm"], "venue": "shyboy-hi-fi"}, {"name": "SHYBOY HI FI", "neighborhood": "Dallas", "address": "1313 Main Street, Dallas, Texas 75202", "url": "https://dice.fm/venue/shyboy-hi-fi-oeobm"}),
        ({"adapter": "turntable", "url": "https://scat.turntabletickets.com", "venue": "scat-jazz-lounge", "category": "music"}, {"name": "Scat Jazz Lounge", "neighborhood": "Downtown Fort Worth", "address": "111 W 4th St #11, Fort Worth, TX 76102", "url": "https://www.scatjazzlounge.com/"}),
        ({"adapter": "prekindle", "url": "https://www.prekindle.com/events/poordavidspub", "venue": "poor-davids-pub"}, {"name": "Poor David's Pub", "neighborhood": "The Cedars", "url": "https://poordavidspub.com/"}),
        ({"adapter": "prekindle", "url": "https://www.prekindle.com/events/hoots-hall", "venue": "hoots-hall", "skip": "dance lessons"}, {"name": "Hoots Hall", "neighborhood": "Burleson", "url": "https://www.hootshall.com/"}),
        ({"adapter": "seetickets_list", "url": "https://dadadallas.com/calendar/", "venue": "club-dada"}, {"name": "Club Dada", "neighborhood": "Deep Ellum", "address": "2720 Elm St, Dallas, TX 75226", "url": "https://dadadallas.com/"}),
        ({"adapter": "tribe_events", "url": "https://communitybeer.com", "name": "Community Beer Co.", "venue": "community-beer", "skip": "trivia|game night|bingo|run club|yoga|market"}, {"name": "Unity Listening Room at Community Beer", "neighborhood": "Design District", "address": "3110 Commonwealth Dr, Dallas, TX 75247", "url": "https://communitybeer.com/"}),
    ],
    "denver": [
        ({'adapter': 'tribe_events', 'url': 'https://buntport.com', 'venue': 'buntport-theater', 'category': 'theater'}, {'name': 'Buntport Theater', 'neighborhood': 'La Alma / Lincoln Park', 'address': '717 Lipan St, Denver, CO 80204', 'url': 'https://buntport.com/'}),
        ({'adapter': 'swallow_hill', 'url': 'https://swallowhillmusic.org/concerts/', 'venue': 'swallow-hill', 'rooms': 'swallow hill|quinlan', 'category': 'music', 'skip': 'pub choir|jam\\b|open stage'}, {'name': 'Swallow Hill Music', 'neighborhood': 'Platt Park', 'address': '71 E Yale Ave, Denver, CO 80210', 'url': 'https://swallowhillmusic.org'}),
        ({'adapter': 'eventbrite_organizer', 'url': 'https://www.eventbrite.com/o/the-soiled-dove-live-at-choppers-121211686721', 'venue': 'soiled-dove', 'category': 'music'}, {'name': "The Soiled Dove at Chopper's", 'neighborhood': 'Cherry Creek', 'address': '80 S Madison St, Denver, CO 80209', 'url': 'https://www.eventbrite.com/o/the-soiled-dove-live-at-choppers-121211686721'}),
        ({'adapter': 'rockhouse', 'url': 'https://cervantesmasterpiece.com/events/', 'venue': 'cervantes-masterpiece-ballroom', 'rooms': {'cervantes-other-side': ['cervantes-other-side', {'name': "Cervantes' Other Side", 'neighborhood': 'Five Points', 'address': '2637 Welton St, Denver, CO 80205', 'url': 'https://cervantesmasterpiece.com/'}]}, 'category': 'music', 'fill_only': True, 'skip': 'celebration of life'}, {'name': "Cervantes' Masterpiece Ballroom", 'neighborhood': 'Five Points', 'address': '2637 Welton St, Denver, CO 80205', 'url': 'https://cervantesmasterpiece.com/'}),
        ({'adapter': 'rockhouse', 'url': 'https://globehall.com/events/', 'venue': 'globe-hall-co', 'category': 'music', 'fill_only': True}, {'name': 'Globe Hall', 'neighborhood': 'Globeville', 'address': '4483 Logan St, Denver, CO 80216', 'url': 'https://globehall.com/'}),
        ({'adapter': 'greek', 'url': 'https://www.theorientaltheater.com/', 'venue': 'oriental-theater', 'fill_only': True}, {'name': 'Oriental Theater', 'neighborhood': 'Berkeley', 'address': '4335 W 44th Ave, Denver, CO 80212', 'url': 'https://www.theorientaltheater.com/'}),
        ({'adapter': 'squarespace_events', 'url': 'https://www.herbsbar.com/live-music-calendar-1', 'venue': 'herbs-denver', 'category': 'music', 'skip': 'trivia'}, {'name': "Herb's", 'neighborhood': 'Ballpark', 'address': '2057 Larimer St, Denver, CO 80205', 'url': 'https://www.herbsbar.com/'}),
        ({'adapter': 'rockhouse', 'url': 'https://goosetowntavern.com/calendar/', 'venue': 'goosetown-tavern', 'category': 'music', 'skip': 'pool tournament|open mic|bingo|karaoke|dine out'}, {'name': 'Goosetown Tavern', 'neighborhood': 'Congress Park', 'address': '3242 E Colfax Ave, Denver, CO 80206', 'url': 'https://goosetowntavern.com/'}),
        ({'adapter': 'tribe_events', 'url': 'https://bohemianlivemusic.org', 'name': "Washington's", 'venue_map': {'washington': 'washington-s', 'armory': 'the-armory-fort-collins'}, 'category': 'music', 'fill_only': True}, None),
        ({"adapter": "tribe_events", "url": "https://risecomedy.com", "venue": "rise-comedy", "name": "RISE Comedy", "category": "comedy", "skip": "class\\b|classes|workshop|jam\\b|open mic|drop-in|access to"}, {"name": "RISE Comedy", "neighborhood": "Ballpark", "address": "1260 22nd St, Denver, CO 80205", "url": "https://risecomedy.com/"}),
        ({"adapter": "museum_cards", "label": "mca denver", "url": "https://mcadenver.org/exhibitions", "venue": "mca-denver", "card": "href=\"https://mcadenver.org/exhibitions/", "kind": "exhibition"}, {"name": "MCA Denver", "neighborhood": "LoDo", "address": "1485 Delgany St, Denver, CO 80202", "url": "https://mcadenver.org/"}),
        ({"adapter": "museum_cards", "label": "denver art museum", "url": "https://www.denverartmuseum.org/en/exhibitions", "venue": "denver-art-museum", "card": "href=\"/en/exhibitions/", "kind": "exhibition", "title": "class=\"title\"[^>]*>(.*?)</div>"}, {"name": "Denver Art Museum", "neighborhood": "Golden Triangle", "address": "100 W 14th Ave Pkwy, Denver, CO 80204", "url": "https://www.denverartmuseum.org/"}),
        ({"adapter": "tixr_site", "url": "https://moxitheater.com/events", "venue": "moxi-theater", "venues": {"Moxi Theater": "moxi-theater"}}, {"name": "Moxi Theater", "neighborhood": "Greeley", "url": "https://moxitheater.com/"}),
        ({"adapter": "venuepilot", "accounts": [15], "venue": "dazzle", "site": "https://www.dazzledenver.com/", "url": "https://www.dazzledenver.com/"}, {"name": "Dazzle", "neighborhood": "Downtown", "address": "1080 14th St, Denver, CO 80202", "url": "https://www.dazzledenver.com/"}),
        ({"adapter": "live_nation", "url": "https://www.hqdenver.com/", "venue": "hq-denver"}, {"name": "HQ Denver", "neighborhood": "Baker", "address": "60 S Broadway, Denver, CO 80209", "url": "https://www.hqdenver.com/"}),
        ({"adapter": "tribe_events", "url": "https://www.chautauqua.com", "name": "Chautauqua Community House", "venue": "chautauqua", "skip": "hike|walk|tour|yoga|lecture"}, {"name": "Chautauqua Community House", "neighborhood": "Boulder", "address": "301 Morning Glory Dr, Boulder, CO 80302", "url": "https://www.chautauqua.com/"}),
        ({"adapter": "squarespace_events", "url": "https://www.thecaribouroom.com/calendar", "venue": "caribou-room"}, {"name": "The Caribou Room", "neighborhood": "Nederland", "address": "55 Indian Peaks Dr, Nederland, CO 80466", "url": "https://www.thecaribouroom.com/"}),
        ({"adapter": "rockhouse", "url": "https://larimerlounge.com/events/", "venue": "larimer-lounge"}, {"name": "Larimer Lounge", "neighborhood": "RiNo", "address": "2721 Larimer St, Denver, CO 80205", "url": "https://larimerlounge.com/"}),
        ({"adapter": "rockhouse", "url": "https://lost-lake.com/events/", "venue": "lost-lake"}, {"name": "Lost Lake", "neighborhood": "East Colfax", "address": "3602 E Colfax Ave, Denver, CO 80206", "url": "https://lost-lake.com/"}),
    ],
    "detroit": [
        ({'adapter': 'tribe_events', 'url': 'https://dirtydogjazz.com', 'venue': 'dirty-dog-jazz-cafe', 'category': 'music'}, {'name': 'Dirty Dog Jazz Cafe', 'neighborhood': 'Grosse Pointe Farms', 'address': '97 Kercheval Ave, Grosse Pointe Farms, MI 48236', 'url': 'https://dirtydogjazz.com/'}),
        ({'adapter': 'lager_house', 'url': 'https://www.thelagerhouse.com/events', 'venue': 'lager-house', 'category': 'music'}, {'name': 'Lager House', 'neighborhood': 'Corktown', 'address': '1254 Michigan Ave, Detroit, MI 48226', 'url': 'https://www.thelagerhouse.com'}),
        ({'adapter': 'event_pages', 'url': 'https://www.amplifyhamtramck.com/', 'link': '/events/[^"]+/', 'limit': 80, 'delay': 0.5, 'venue_map': {'.': 'amplify'}, 'venue': 'amplify', 'category': 'music'}, {'name': 'Amplify', 'neighborhood': 'Hamtramck', 'address': '2932 Caniff Ave, Hamtramck, MI 48212', 'url': 'https://www.amplifyhamtramck.com/'}),
        ({'adapter': 'heading_cards', 'url': 'https://thecrofoot.com/events/', 'venue': 'the-crofoot-ballroom', 'card': '<article id="post-', 'heading': 'div', 'heading_class': 'event-title', 'only': '@ The (Crofoot|Pike Room)', 'rooms': {'Pike Room': ['the-pike-room', {'name': 'The Pike Room', 'neighborhood': 'Pontiac', 'address': '1 S Saginaw St, Pontiac, MI 48342', 'url': 'https://thecrofoot.com/'}]}, 'category': 'music', 'fill_only': True}, {'name': 'The Crofoot Ballroom', 'neighborhood': 'Pontiac', 'address': '1 S Saginaw St, Pontiac, MI 48342', 'url': 'https://thecrofoot.com/'}),
        ({'adapter': 'ticketweb_plugin', 'url': 'https://blindpigmusic.com/', 'venue': 'blind-pig', 'category': 'music', 'skip': 'moth storyslam|music school'}, {'name': 'Blind Pig', 'neighborhood': 'Ann Arbor', 'address': '208 S 1st St, Ann Arbor, MI 48104', 'url': 'https://blindpigmusic.com/'}),
        ({"adapter": "museum_cards", "label": "charles h wright museum", "url": "https://www.thewright.org/whats-on/events", "venue": "charles-h-wright-museum", "card": "href=\"/events/", "skip": "virtual|annual meeting"}, {"name": "Charles H. Wright Museum of African American History", "neighborhood": "Midtown", "address": "315 E Warren Ave, Detroit, MI 48201", "url": "https://www.thewright.org/"}),
        ({"adapter": "museum_cards", "label": "mocad", "url": "https://mocadetroit.org/events/", "venue": "mocad", "card": "href=\"https://mocadetroit.org/event/"}, {"name": "MOCAD", "neighborhood": "Midtown", "address": "4454 Woodward Ave, Detroit, MI 48201", "url": "https://mocadetroit.org/"}),
        ({"adapter": "tribe_events", "url": "https://cliffbells.com", "name": "Cliff Bell's", "venue": "cliff-bells"}, {"name": "Cliff Bell's", "neighborhood": "Downtown", "address": "2030 Park Ave, Detroit, MI 48226", "url": "https://cliffbells.com/"}),
        ({"adapter": "tribe_events", "url": "https://bluellamaclub.com", "name": "Blue LLama Jazz Club", "venue": "blue-llama"}, {"name": "Blue LLama Jazz Club", "neighborhood": "Ann Arbor", "address": "314 S Main St, Ann Arbor, MI 48104", "url": "https://bluellamaclub.com/"}),
        ({"adapter": "tribe_events", "url": "https://www.trinityhousetheatre.org", "name": "Trinity House Theatre", "venue": "trinity-house-theatre"}, {"name": "Trinity House Theatre", "neighborhood": "Livonia", "address": "38840 W Six Mile Rd, Livonia, MI 48152", "url": "https://www.trinityhousetheatre.org/"}),
        ({"adapter": "tribe_events", "url": "https://theark.org", "name": "The Ark", "venue": "the-ark"}, {"name": "The Ark", "neighborhood": "Ann Arbor", "address": "316 S Main St, Ann Arbor, MI 48104", "url": "https://theark.org/"}),
        ({"adapter": "tribe_events", "url": "https://www.kerrytownconcerthouse.com", "name": "Kerrytown Concert House", "venue": "kerrytown-concert-house"}, {"name": "Kerrytown Concert House", "neighborhood": "Ann Arbor", "address": "415 N 4th Ave, Ann Arbor, MI 48104", "url": "https://www.kerrytownconcerthouse.com/"}),
        ({"adapter": "ticketweb_plugin", "url": "https://www.tokenlounge.com/event/", "venue": "token-lounge"}, {"name": "Token Lounge", "neighborhood": "Westland", "address": "28949 Joy Rd, Westland, MI 48185", "url": "https://www.tokenlounge.com/"}),
        ({"adapter": "ticketweb_plugin", "url": "https://www.diamondbackmusichall.com/", "venue": "diamondback-music-hall"}, {"name": "Diamondback Music Hall", "neighborhood": "Belleville", "address": "49345 S I-94 Service Dr, Belleville, MI 48111", "url": "https://www.diamondbackmusichall.com/"}),
    ],
    "indianapolis": [
        ({'adapter': 'alamo', 'label': 'alamo indianapolis', 'category': 'film', 'url': 'https://drafthouse.com/s/mother/v2/schedule/market/indianapolis', 'site': 'https://drafthouse.com/indianapolis', 'venue': 'alamo-indianapolis'}, {'name': 'Alamo Drafthouse Indianapolis', 'neighborhood': 'Lafayette Square', 'address': '3898 Lafayette Rd, Indianapolis, IN 46254', 'url': 'https://drafthouse.com/indianapolis'}),
        ({'adapter': 'webflow_show_pages', 'url': 'https://calendar.thejazzkitchen.com/shows', 'venue': 'the-jazz-kitchen', 'card': '<div fs-list-element="item" role="listitem"', 'link': '/shows/[a-z0-9-]+', 'category': 'music', 'skip': 'jazz jam', 'title_categories': [['comedy', 'comedy']]}, {'name': 'The Jazz Kitchen', 'neighborhood': 'Broad Ripple', 'address': '5377 N College Ave, Indianapolis, IN 46220', 'url': 'https://thejazzkitchen.com/'}),
        ({'adapter': 'tnew', 'url': 'https://tickets.indianapolissymphony.org', 'venue': 'hilbert-circle-theatre', 'production_titles': True, 'days': 240, 'category': 'music', 'skip': 'first thursday|aperitifs|teddy bear|nutcracker|messiah|at uindy|at butler|ballets russes'}, {'name': 'Hilbert Circle Theatre', 'neighborhood': 'Downtown', 'address': '45 Monument Cir, Indianapolis, IN 46204', 'url': 'https://www.indianapolissymphony.org/'}),
        ({'adapter': 'eventbrite_organizer', 'url': 'https://www.eventbrite.com/o/healer-19887804906', 'venue': 'healer', 'category': 'music', 'trim': '\\s+live at Healer\\s*$'}, {'name': 'Healer', 'neighborhood': 'Southside', 'address': '3631 E Raymond St, Indianapolis, IN 46203', 'url': 'https://www.eventbrite.com/o/healer-19887804906'}),
        ({'adapter': 'elevent_next', 'url': 'https://kankanindy.com/', 'venue': 'kan-kan-cinema', 'category': 'film', 'skip': 'trivia'}, {'name': 'Kan-Kan Cinema', 'neighborhood': 'Windsor Park', 'address': '1258 Windsor St, Indianapolis, IN 46201', 'url': 'https://kankanindy.com/'}),
        ({'adapter': 'drupal_month_events', 'url': 'https://www.thebishopbar.com/events', 'venue': 'the-bishop', 'category': 'music', 'trim': '^Presented by Spirit of .68\\s+'}, {'name': 'The Bishop', 'neighborhood': 'Bloomington', 'address': '123 S Walnut St, Bloomington, IN 47404', 'url': 'https://www.thebishopbar.com/'}),
        ({'adapter': 'tribe_events', 'url': 'https://hifiindy.com', 'venue': 'the-hi-fi-indianapolis', 'name': 'HI-FI', 'category': 'music'}, {'name': 'HI-FI', 'neighborhood': 'Fountain Square', 'address': '1043 Virginia Ave, Suite 4, Indianapolis, IN 46203', 'url': 'https://hifiindy.com/'}),
        ({'adapter': 'heading_cards', 'url': 'https://www.thevogue.com/calendar', 'venue': 'the-vogue', 'card': 'role="listitem" class="swiper-slide', 'drop': '<div class="published_at_hidden">.*?</div>', 'category': 'music'}, {'name': 'The Vogue', 'neighborhood': 'Broad Ripple', 'address': '6259 N College Ave, Indianapolis, IN 46220', 'url': 'https://www.thevogue.com/'}),
        ({"adapter": "live_nation", "url": "https://indianapolis.heliumcomedy.com/", "venue": "helium-comedy-club-indianapolis", "category": "comedy"}, {"name": "Helium Comedy Club", "neighborhood": "Downtown", "address": "10 W Georgia St, Indianapolis, IN 46225", "url": "https://indianapolis.heliumcomedy.com/"}),
        ({"adapter": "museum_cards", "label": "indiana state museum", "url": "https://www.indianamuseum.org/things-to-do/events/", "venue": "indiana-state-museum", "card": "href=\"https://www.indianamuseum.org/event/"}, {"name": "Indiana State Museum", "neighborhood": "White River State Park", "address": "650 W Washington St, Indianapolis, IN 46204", "url": "https://www.indianamuseum.org/"}),
        ({"adapter": "webflow_shows", "url": "https://buskirkchumley.org/events/", "venue": "buskirk-chumley", "card": "class=\"tile\"", "link": "buskirkchumley\\.org/events/[a-z]", "title_in_link": True}, {"name": "Buskirk-Chumley Theater", "neighborhood": "Bloomington", "address": "114 E Kirkwood Ave, Bloomington, IN 47408", "url": "https://buskirkchumley.org/"}),
        ({"adapter": "live_nation", "url": "https://www.comedyattic.com/", "category": "comedy", "venue": "the-comedy-attic"}, {"name": "The Comedy Attic", "neighborhood": "Bloomington", "address": "123 S Walnut St, Bloomington, IN 47404", "url": "https://www.comedyattic.com/"}),
        ({"adapter": "squarespace_events", "url": "https://www.blackcirclebrewing.com/events", "venue": "black-circle-brewing"}, {"name": "Black Circle Brewing Co.", "neighborhood": "Meridian-Kessler", "address": "2201 E 46th St, Indianapolis, IN 46205", "url": "https://www.blackcirclebrewing.com/"}),
    ],
    "kansas-city": [
        ({'adapter': 'showare_xml', 'label': 'knuckleheads', 'url': 'https://www.niceguyrecords.net/cincyticket/proxy.php', 'place': '^knuckleheads', 'venue': 'knuckleheads', 'category': 'music'}, {'name': 'Knuckleheads', 'neighborhood': 'East Bottoms', 'address': '2715 Rochester Ave, Kansas City, MO 64120', 'url': 'https://www.knuckleheadskc.com'}),
        ({'adapter': 'sugar_calendar', 'url': 'https://aztecshawnee.com/all-events/concerts/', 'venue': 'aztec-theater', 'category': 'music'}, {'name': 'Aztec Theater', 'neighborhood': 'Shawnee', 'address': '11119 Johnson Dr, Shawnee, KS 66203', 'url': 'https://aztecshawnee.com'}),
        ({'adapter': 'heading_cards', 'url': 'https://www.therecordbar.com/shows', 'venue': 'recordbar', 'card': 'role="listitem" class="uui-layout88_item', 'heading': 'h2', 'category': 'music', 'skip': 'trivia|closed|private|dating show'}, {'name': 'recordBar', 'neighborhood': 'Crossroads', 'address': '1520 Grand Blvd, Kansas City, MO 64108', 'url': 'https://www.therecordbar.com/'}),
        ({'adapter': 'tribe_events', 'url': 'https://follytheater.org', 'venue': 'folly-theater', 'name': 'Folly Theater', 'category': 'music', 'title_categories': [['parody|comedy', 'comedy'], ['ballet|ailey|dance|cabaret', 'theater']], 'skip': "pinocchio|caterpillar|click, clack|stinky cheese|kaboom|carver|zuzu|art for art|cancel"}, {'name': 'Folly Theater', 'neighborhood': 'Downtown', 'address': '300 W 12th St, Kansas City, MO 64105', 'url': 'https://follytheater.org/'}),
        ({'adapter': 'ical_feed', 'url': 'https://americanjazzmuseum.org/events.ics', 'venue': 'blue-room', 'category': 'music', 'trim': '\\s+at the Blue Room\\s*$'}, {'name': 'The Blue Room', 'neighborhood': '18th & Vine', 'address': '1616 E 18th St, Kansas City, MO 64108', 'url': 'https://americanjazzmuseum.org/blue-room/'}),
        ({"adapter": "squarespace_events", "url": "https://www.thebrickkc.com/thebrickevents", "venue": "the-brick-kc", "category": "music", "skip": "happy hour"}, {"name": "The Brick", "neighborhood": "Crossroads", "address": "1727 McGee St, Kansas City, MO 64108", "url": "https://www.thebrickkc.com/"}),
        ({"adapter": "seatengine", "url": "https://www.thecomedyclubkc.com/events", "venue": "comedy-club-of-kansas-city", "category": "comedy"}, {"name": "The Comedy Club of Kansas City", "neighborhood": "South Kansas City", "address": "1130 W 103rd St, Kansas City, MO 64114", "url": "https://www.thecomedyclubkc.com/"}),
        ({"adapter": "live_nation", "url": "https://www.theshipkc.com/", "venue": "the-ship"}, {"name": "The Ship", "neighborhood": "West Bottoms", "address": "1221 Union Ave, Kansas City, MO 64101", "url": "https://www.theshipkc.com/"}),
        ({"adapter": "tribe_events", "url": "https://www.replaylounge.com", "name": "Replay Lounge", "venue": "replay-lounge"}, {"name": "Replay Lounge", "neighborhood": "Lawrence", "address": "946 Massachusetts St, Lawrence, KS 66044", "url": "https://www.replaylounge.com/"}),
        ({"adapter": "squarespace_events", "url": "https://vinestbrewing.com/calendar", "venue": "vine-street-brewing"}, {"name": "Vine Street Brewing", "neighborhood": "18th & Vine", "address": "2010 Vine St, Kansas City, MO 64108", "url": "https://vinestbrewing.com/"}),
    ],
    "miami": [
        ({'adapter': 'feed_show_blocks', 'label': 'coral gables art cinema', 'url': 'https://gablescinema.com/', 'venue': 'coral-gables-art-cinema', 'category': 'film'}, {'name': 'Coral Gables Art Cinema', 'neighborhood': 'Coral Gables', 'address': '260 Aragon Ave, Coral Gables, FL 33134', 'url': 'https://gablescinema.com/'}),
        ({'adapter': 'feed_show_blocks', 'label': 'coral gables art cinema coming soon', 'url': 'https://gablescinema.com/coming-soon/', 'venue': 'coral-gables-art-cinema', 'category': 'film'}, {'name': 'Coral Gables Art Cinema', 'neighborhood': 'Coral Gables', 'address': '260 Aragon Ave, Coral Gables, FL 33134', 'url': 'https://gablescinema.com/'}),
        ({'adapter': 'tribe_events', 'url': 'https://miamibeachbandshell.com', 'venue': 'miami-beach-bandshell', 'name': 'Miami Beach Bandshell', 'category': 'music', 'skip': 'frozen|run santa|art by the sea|benefit'}, {'name': 'Miami Beach Bandshell', 'neighborhood': 'North Beach', 'address': '7275 Collins Ave, Miami Beach, FL 33141', 'url': 'https://miamibeachbandshell.com/'}),
        ({"adapter": "tribe_events", "url": "https://thebass.org/", "venue": "the-bass", "name": "The Bass", "category": "museum", "skip": "\\btours?\\b|class\\b|classes|workshop|camp\\b|members?\\b|story ?time|toddler|homeschool|sensory|yoga|rental|field trip|birthday|educator|drop-in|family day|kids?\\b|preschool|meditation|virtual|online|closed|gala|donor|volunteer|teen|open studio|art passport|pop up|the shop"}, {"name": "The Bass", "neighborhood": "Miami Beach", "address": "2100 Collins Ave, Miami Beach, FL 33139", "url": "https://thebass.org/"}),
        ({"adapter": "live_nation", "url": "https://www.palmbeachimprov.com/", "venue": "palm-beach-improv", "category": "comedy"}, {"name": "Palm Beach Improv", "neighborhood": "Wellington", "address": "10300 Forest Hill Blvd, Wellington, FL 33414", "url": "https://www.palmbeachimprov.com/"}),
        ({"adapter": "live_nation", "url": "https://www.improvftl.com/", "venue": "fort-lauderdale-improv", "category": "comedy"}, {"name": "Fort Lauderdale Improv", "neighborhood": "Dania Beach", "address": "177 N Pointe Dr, Dania Beach, FL 33004", "url": "https://www.improvftl.com/"}),
        ({"adapter": "live_nation", "url": "https://www.miamiimprov.com/", "venue": "miami-improv-comedy-club-and-dinner-theater", "category": "comedy"}, {"name": "Miami Improv", "neighborhood": "Doral", "address": "3450 NW 83rd Ave #224, Doral, FL 33122", "url": "https://www.miamiimprov.com/"}),
        ({"adapter": "museum_cards", "label": "ica miami", "url": "https://icamiami.org/exhibitions/", "venue": "ica-miami", "card": "href=\"https://icamiami.org/exhibition/", "kind": "exhibition"}, {"name": "ICA Miami", "neighborhood": "Design District", "address": "61 NE 41st St, Miami, FL 33137", "url": "https://icamiami.org/"}),
        ({"adapter": "turntable", "url": "https://all-that-jazz.turntabletickets.com", "venue": "all-that-jazz", "category": "music"}, {"name": "All That Jazz", "neighborhood": "Sunrise", "address": "3491 Hiatus Rd, Sunrise, FL 33351", "url": "https://www.allthatjazzcafe.com/"}),
        ({"adapter": "live_nation", "url": "https://www.lunastarcafe.com/", "venue": "luna-star-cafe", "local_times": True}, {"name": "Luna Star Cafe", "neighborhood": "North Miami", "address": "775 NE 125th St, North Miami, FL 33161", "url": "https://www.lunastarcafe.com/"}),
        ({"adapter": "live_nation", "url": "https://www.propagandalw.com/", "venue": "propaganda"}, {"name": "Propaganda", "neighborhood": "Lake Worth Beach", "address": "6 S J St, Lake Worth Beach, FL 33460", "url": "https://www.propagandalw.com/"}),
        ({"adapter": "tribe_events", "url": "https://artsgarage.org", "name": "Arts Garage", "venue": "arts-garage"}, {"name": "Arts Garage", "neighborhood": "Delray Beach", "address": "94 NE 2nd Ave, Delray Beach, FL 33444", "url": "https://artsgarage.org/"}),
    ],
    "minneapolis": [
        ({'adapter': 'alamo', 'label': 'alamo woodbury', 'category': 'film', 'url': 'https://drafthouse.com/s/mother/v2/schedule/market/twin-cities', 'site': 'https://drafthouse.com/twin-cities', 'venue': 'alamo-woodbury'}, {'name': 'Alamo Drafthouse Woodbury', 'neighborhood': 'Woodbury', 'address': '9060 Hudson Rd, Woodbury, MN 55125', 'url': 'https://drafthouse.com/twin-cities'}),
        ({'adapter': 'nightjar_cinema', 'label': 'trylon cinema', 'url': 'https://www.trylon.org/calendar/', 'venue': 'trylon-cinema', 'category': 'film', 'local_time': True}, {'name': 'Trylon Cinema', 'neighborhood': 'Longfellow', 'address': '2820 E 33rd St, Minneapolis, MN 55406', 'url': 'https://www.trylon.org/'}),
        ({'adapter': 'nightjar_cinema', 'label': 'comedy corner underground', 'url': 'https://www.comedycornerunderground.com/', 'venue': 'comedy-corner-underground', 'category': 'comedy'}, {'name': 'Comedy Corner Underground', 'neighborhood': 'Northeast', 'address': '400 E Hennepin Ave, Minneapolis, MN 55414', 'url': 'https://www.comedycornerunderground.com/'}),
        ({'adapter': 'piecal_events', 'url': 'https://skywaytheatre.com/events/', 'venue': 'skyway-theatre', 'category': 'music'}, {'name': 'Skyway Theatre', 'neighborhood': 'Downtown', 'address': '711 Hennepin Ave, Minneapolis, MN 55403', 'url': 'https://skywaytheatre.com/'}),
        ({'adapter': 'club331', 'url': 'https://331club.com/', 'venue': '331-club', 'category': 'music', 'skip': 'trivia|spelling bee|karaoke|meat raffle'}, {'name': '331 Club', 'neighborhood': 'Northeast', 'address': '331 13th Ave NE, Minneapolis, MN 55413', 'url': 'https://331club.com/'}),
        ({'adapter': 'rockhouse', 'url': 'https://cabooze.com/events/', 'venue': 'cabooze'}, {'name': 'The Cabooze', 'neighborhood': 'West Bank', 'address': '917 Cedar Ave S, Minneapolis, MN 55404', 'url': 'https://cabooze.com/'}),
        ({'adapter': 'show_times_pages', 'url': 'https://chanhassendt.com/', 'venue': 'chanhassen-dinner-theatres', 'types': {'wpbm-av-show': 'music', 'wpbm-av-comedy-show': 'comedy', 'wpbm-av-drag-show': 'theater'}, 'limit': 12}, {'name': 'Chanhassen Dinner Theatres', 'neighborhood': 'Chanhassen', 'address': '501 W 78th St, Chanhassen, MN 55317', 'url': 'https://chanhassendt.com/'}),
        ({'adapter': 'hennepin_venue', 'url': 'https://hennepinarts.org/venues/dudley-riggs-theatre', 'venue': 'brave-new-workshop', 'place': 'Dudley Riggs', 'category': 'comedy'}, {'name': 'Brave New Workshop', 'neighborhood': 'Downtown', 'address': '824 Hennepin Ave, Minneapolis, MN 55403', 'url': 'https://hennepinarts.org/venues/dudley-riggs-theatre'}),
        ({'adapter': 'heading_cards', 'url': 'https://first-avenue.com/shows/', 'venue': 'first-avenue', 'months': 4, 'month_query': '?start_date=%Y%m01', 'card': '<div class="show_list_item"', 'heading': 'h4', 'only': 'Turf Club|7th St Entry|Fitzgerald|Fine Line|First Ave|Palace Theatre', 'rooms': {'First Ave(nue)? &': 'first-avenue', 'Turf Club': ['turf-club', {'name': 'Turf Club', 'neighborhood': 'Midway, St. Paul', 'address': '1601 University Ave W, St Paul, MN 55104', 'url': 'https://first-avenue.com/'}], '7th St Entry': ['7th-street-entry', {'name': '7th St Entry', 'neighborhood': 'Downtown', 'address': '701 N 1st Ave, Minneapolis, MN 55403', 'url': 'https://first-avenue.com/'}], 'Fitzgerald': ['fitzgerald-theater', {'name': 'Fitzgerald Theater', 'neighborhood': 'Downtown St. Paul', 'address': '10 E Exchange St, St Paul, MN 55101', 'url': 'https://first-avenue.com/'}], 'Fine Line': ['fine-line-music-cafe', {'name': 'Fine Line', 'neighborhood': 'North Loop', 'address': '318 N 1st Ave, Minneapolis, MN 55401', 'url': 'https://first-avenue.com/'}], 'Palace Theatre': ['palace-theatre-mn', {'name': 'Palace Theatre', 'neighborhood': 'Downtown St. Paul', 'address': '17 W 7th Pl, St Paul, MN 55102', 'url': 'https://first-avenue.com/'}]}, 'category': 'music', 'fill_only': True, 'title_categories': [['ballet|nutcracker|the musical', 'theater'], ['night vale', 'other']], 'skip': '^@$|private event|wrestling|merch pop'}, {'name': 'First Avenue', 'neighborhood': 'Downtown', 'address': '701 N 1st Ave, Minneapolis, MN 55403', 'url': 'https://first-avenue.com/'}),
        ({'adapter': 'squarespace_events', 'url': 'https://www.thecedar.org/events', 'venue': 'the-cedar-cultural-center', 'category': 'music', 'skip': 'sound bath'}, {'name': 'The Cedar Cultural Center', 'neighborhood': 'West Bank', 'address': '416 Cedar Ave S, Minneapolis, MN 55454', 'url': 'https://www.thecedar.org/'}),
        ({'adapter': 'heading_cards', 'url': 'https://www.thehookmpls.com/events', 'venue': 'hook-and-ladder-theater', 'card': '<li class="event-row"', 'heading': 'h3', 'category': 'music', 'skip': 'fashion show|bong show|private'}, {'name': 'Hook and Ladder Theater', 'neighborhood': 'Longfellow', 'address': '3010 Minnehaha Ave, Minneapolis, MN 55406', 'url': 'https://www.thehookmpls.com/'}),
        ({"adapter": "tribe_events", "url": "https://www.asimn.org/", "venue": "american-swedish-institute", "name": "American Swedish Institute", "category": "museum", "skip": "\\btours?\\b|class\\b|classes|workshop|camp\\b|members?\\b|story ?time|toddler|homeschool|sensory|yoga|rental|field trip|birthday|educator|drop-in|family day|kids?\\b|preschool|meditation|virtual|online|closed|gala|donor|volunteer|teen|makers night|book circle|conversation group|learn swedish|baby jams|demo:"}, {"name": "American Swedish Institute", "neighborhood": "Phillips", "address": "2600 Park Ave, Minneapolis, MN 55407", "url": "https://www.asimn.org/"}),
        ({"adapter": "museum_cards", "label": "walker exhibitions", "url": "https://www.walkerart.org/exhibitions/", "venue": "walker-art-center", "card": "href=\"https://www.walkerart.org/whats-on/", "kind": "exhibition"}, {"name": "Walker Art Center", "neighborhood": "Lowry Hill", "address": "725 Vineland Pl, Minneapolis, MN 55403", "url": "https://walkerart.org/"}),
        ({"adapter": "squarespace_events", "url": "https://hellskitcheninc.com/new-events", "venue": "hells-kitchen", "category": "music", "skip": "^closed|private event"}, {"name": "Hell's Kitchen", "neighborhood": "Downtown", "address": "80 S 9th St, Minneapolis, MN 55402", "url": "https://hellskitcheninc.com/"}),
        ({"adapter": "squarespace_events", "url": "https://www.berlinmpls.com/calendar", "venue": "berlin-minneapolis", "category": "music", "skip": "^closed|private event"}, {"name": "Berlin", "neighborhood": "North Loop", "address": "204 N 1st St, Minneapolis, MN 55401", "url": "https://www.berlinmpls.com/"}),
        ({"adapter": "turntable", "url": "https://icehouse.turntabletickets.com", "venue": "icehouse", "category": "music"}, {"name": "Icehouse", "neighborhood": "Whittier", "address": "2528 Nicollet Ave S, Minneapolis, MN 55404", "url": "https://www.icehousempls.com/"}),
        ({"adapter": "squarespace_events", "url": "https://theparkwaytheater.com/all-events", "venue": "parkway-theater"}, {"name": "Parkway Theater", "neighborhood": "Standish", "address": "4814 Chicago Ave, Minneapolis, MN 55417", "url": "https://theparkwaytheater.com/"}),
        ({"adapter": "tribe_events", "url": "https://www.dakotacooks.com", "name": "Dakota", "venue": "dakota", "skip": "private event"}, {"name": "Dakota", "neighborhood": "Downtown", "address": "1010 Nicollet Mall, Minneapolis, MN 55403", "url": "https://www.dakotacooks.com/"}),
        ({"adapter": "tribe_events", "url": "https://whitesquirrelbar.com", "name": "White Squirrel Bar", "venue": "white-squirrel"}, {"name": "White Squirrel Bar", "neighborhood": "St. Paul", "address": "974 W 7th St, St. Paul, MN 55102", "url": "https://whitesquirrelbar.com/"}),
        ({"adapter": "tribe_events", "url": "https://medinaentertainment.com", "name": "Medina Entertainment Center", "venue": "medina-entertainment-center"}, {"name": "Medina Entertainment Center", "neighborhood": "Medina", "address": "500 MN-55, Medina, MN 55340", "url": "https://medinaentertainment.com/"}),
    ],
    "nashville": [
        ({'adapter': 'film_listing_pages', 'url': 'https://www.belcourt.org/films/', 'link': 'https://www.belcourt.org/films/[a-z0-9-]+/', 'venue': 'belcourt-theatre', 'category': 'film', 'uncaps': True}, {'name': 'Belcourt Theatre', 'neighborhood': 'Hillsboro Village', 'address': '2102 Belcourt Ave, Nashville, TN 37212', 'url': 'https://www.belcourt.org/'}),
        ({'adapter': 'thundertix', 'url': 'https://nashvillejazzworkshop.thundertix.com', 'venue': 'nashville-jazz-workshop', 'category': 'music', 'skip': 'jazz on the move|at the frist'}, {'name': 'Nashville Jazz Workshop (Jazz Cave)', 'neighborhood': 'North Nashville', 'address': '1012 Buchanan St, Nashville, TN 37208', 'url': 'https://nashvillejazz.org/'}),
        ({'adapter': 'wix_event_data', 'url': 'https://bootleggersnashville.com/', 'venue': 'bootleggers-inn', 'category': 'music'}, {'name': 'Bootleggers Inn', 'neighborhood': 'Lower Broadway', 'address': '207 Broadway, Nashville, TN 37201', 'url': 'https://bootleggersnashville.com/'}),
        ({'adapter': 'tribe_events', 'url': 'https://stationinn.com', 'venue': 'station-inn', 'name': 'The Station Inn', 'category': 'music', 'trim': '\\s*\\$\\d+(\\.\\d\\d)?\\s*$'}, {'name': 'The Station Inn', 'neighborhood': 'The Gulch', 'address': '402 12th Ave S, Nashville, TN 37203', 'url': 'https://stationinn.com/'}),
        ({'adapter': 'greek', 'url': 'https://listeningroomcafe.com/nashville-shows/', 'venue': 'listening-room-cafe', 'category': 'music'}, {'name': 'Listening Room Cafe', 'neighborhood': 'SoBro', 'address': '618 4th Ave S, Nashville, TN 37210', 'url': 'https://listeningroomcafe.com/'}),
        ({'adapter': 'rockhouse', 'url': 'https://endnashville.com/events/', 'venue': 'the-end-nashville', 'category': 'music', 'trim': '\\s*[–-]\\s*(18|21)\\+.*$'}, {'name': 'The End', 'neighborhood': 'Elliston Place', 'address': '2219 Elliston Pl, Nashville, TN 37203', 'url': 'https://endnashville.com/'}),
        ({'adapter': 'heading_cards', 'url': 'https://canneryhall.com/calendar/', 'venue': 'cannery-hall', 'card': 'name="pk-eachevent"', 'heading': 'div', 'heading_class': 'pk-headline', 'drop': 'Doors\\s*[\\d:]+\\s*[ap]m,?', 'rooms': {'The Mil\\b': ['cannery-hall-the-mil', {'name': 'The Mil at Cannery Hall', 'neighborhood': 'SoBro', 'address': '1 Cannery Row, Nashville, TN 37203', 'url': 'https://canneryhall.com/'}], 'Row One': ['cannery-hall-row-one', {'name': 'Row One at Cannery Hall', 'neighborhood': 'SoBro', 'address': '1 Cannery Row, Nashville, TN 37203', 'url': 'https://canneryhall.com/'}]}, 'category': 'music', 'fill_only': True}, {'name': 'Cannery Hall', 'neighborhood': 'SoBro', 'address': '1 Cannery Row, Nashville, TN 37203', 'url': 'https://canneryhall.com/'}),
        ({"adapter": "rockhouse", "url": "https://nashville.zanies.com/", "venue": "zanies-nashville", "category": "comedy"}, {"name": "Zanies Nashville", "neighborhood": "Melrose", "address": "2025 8th Ave S, Nashville, TN 37204", "url": "https://nashville.zanies.com/"}),
        ({"adapter": "tribe_events", "url": "https://www.nmaam.org/", "venue": "nmaam", "name": "National Museum of African American Music", "category": "museum", "skip": "free wednesdays|pilates|toy drive|tiny beatz|member"}, {"name": "National Museum of African American Music", "neighborhood": "Downtown", "address": "510 Broadway, Nashville, TN 37203", "url": "https://www.nmaam.org/"}),
        ({"adapter": "webflow_shows", "url": "https://www.drkmttrcollective.com/shows", "venue": "drkmttr", "card": "class=\"event\"", "title": "event__title", "link": "app\\.opendate\\.io/e/", "skip": "bingo"}, {"name": "DRKMTTR", "neighborhood": "East Nashville", "address": "1111 Dickerson Pike, Nashville, TN 37207", "url": "https://www.drkmttrcollective.com/"}),
        ({"adapter": "ical_feed", "url": "https://awsapi.citywinery.com/feeds/Nashville/events.ics", "venue": "city-winery-nashville", "label": "city winery", "skip": "winery tour|wine tasting|wine class|blending|brunch|private"}, {"name": "City Winery Nashville", "neighborhood": "Downtown", "address": "609 Lafayette St, Nashville, TN 37203", "url": "https://citywinery.com/nashville"}),
    ],
    "new-orleans": [
        ({'adapter': 'simpletix_pinboard', 'label': 'the broadside', 'url': 'https://broadsidenola.com/events/', 'application': '5debef8f-83a5-4e6f-945e-cbd8397255e0', 'venue': 'the-broadside', 'category_map': [['film', 'film'], ['comedy', 'comedy'], ['music', 'music']], 'skip': 'feed the need|gift bizarre|market|bazaar'}, {'name': 'The Broadside', 'neighborhood': 'Mid-City', 'address': '600 N Broad St, New Orleans, LA 70119', 'url': 'https://broadsidenola.com'}),
        ({'adapter': 'text_schedule', 'url': 'https://bamboulasmusic.com/livemusicschedule/', 'venue': 'bamboulas', 'category': 'music'}, {'name': "Bamboula's", 'neighborhood': 'Marigny', 'address': '514 Frenchmen St, New Orleans, LA 70116', 'url': 'https://bamboulasmusic.com'}),
        ({'adapter': 'eventbrite_organizer', 'url': 'https://www.eventbrite.com/o/dew-drop-inn-hotel-lounge-79401022553', 'venue': 'dew-drop-inn', 'category': 'music'}, {'name': 'Dew Drop Inn', 'neighborhood': 'Central City', 'address': '2836 LaSalle St, New Orleans, LA 70115', 'url': 'https://www.dewdropinnnola.com/'}),
        ({'adapter': 'squarespace_events', 'url': 'https://www.bluenilelive.com/calendar-tickets-', 'venue': 'blue-nile', 'category': 'music'}, {'name': 'Blue Nile', 'neighborhood': 'Marigny', 'address': '532 Frenchmen St, New Orleans, LA 70116', 'url': 'https://www.bluenilelive.com/'}),
        ({'adapter': 'squarespace_events', 'url': 'https://www.3musesnola.com/music', 'venue': 'three-muses', 'category': 'music'}, {'name': 'Three Muses', 'neighborhood': 'Marigny', 'address': '536 Frenchmen St, New Orleans, LA 70116', 'url': 'https://www.3musesnola.com/'}),
        ({'adapter': 'month_cells', 'url': 'https://www.preservationhall.com/calendar/', 'venue': 'preservation-hall', 'day': "<div id='day-\\d+' class='date day", 'event': '<li class="event ', 'title': 'class="event__title">(.*?)</p>', 'category': 'music'}, {'name': 'Preservation Hall', 'neighborhood': 'French Quarter', 'address': '726 St Peter St, New Orleans, LA 70116', 'url': 'https://www.preservationhall.com/'}),
        ({"adapter": "tribe_events", "url": "https://ogdenmuseum.org/", "venue": "ogden-museum-of-southern-art", "name": "Ogden Museum of Southern Art", "category": "museum", "skip": "hey y.all art talk|free admission|camp\\b|closed|closing|baby|members?\\b"}, {"name": "Ogden Museum of Southern Art", "neighborhood": "Warehouse District", "address": "925 Camp St, New Orleans, LA 70130", "url": "https://ogdenmuseum.org/"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["siberia-arv2"], "venue": "siberia"}, {"name": "Siberia", "neighborhood": "New Orleans", "address": "2227 Saint Claude Avenue, New Orleans, Louisiana 70117", "url": "https://dice.fm/venue/siberia-arv2"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["saturn-bar-nen8"], "venue": "saturn-bar"}, {"name": "Saturn Bar", "neighborhood": "New Orleans", "address": "3067 St Claude Ave, New Orleans, LA 70117", "url": "https://dice.fm/venue/saturn-bar-nen8"}),
        ({"adapter": "wix_events", "url": "https://www.mapleleafbar.com/calendar", "venue": "maple-leaf"}, {"name": "Maple Leaf Bar", "neighborhood": "Carrollton", "address": "8316 Oak St, New Orleans, LA 70118", "url": "https://www.mapleleafbar.com/"}),
        ({"adapter": "live_nation", "url": "https://www.marignyoperahouse.org/", "venue": "marigny-opera-house"}, {"name": "Marigny Opera House", "neighborhood": "Marigny", "address": "725 St Ferdinand St, New Orleans, LA 70117", "url": "https://www.marignyoperahouse.org/"}),
        ({"adapter": "squarespace_events", "url": "https://nolajazzmuseum.org/events", "venue": "new-orleans-jazz-museum"}, {"name": "New Orleans Jazz Museum", "neighborhood": "French Quarter", "address": "400 Esplanade Ave, New Orleans, LA 70116", "url": "https://nolajazzmuseum.org/"}),
    ],
    "new-york": [
        ({'adapter': 'eventbrite_organizer', 'url': 'https://www.eventbrite.com/o/cafe-wha-35169766023', 'venue': 'cafe-wha', 'category': 'music', 'skip': 'house band'}, {'name': 'Cafe Wha?', 'neighborhood': 'Greenwich Village', 'address': '115 MacDougal St, New York, NY 10012', 'url': 'https://www.cafewha.com/'}),
        ({"adapter": "nightjar_cinema", "url": "https://www.govs.com/", "venue": "governors-comedy-club", "place": "Levittown", "category": "comedy"}, {"name": "Governor's Comedy Club", "neighborhood": "Levittown", "address": "90 Division Ave, Levittown, NY 11756", "url": "https://www.govs.com/"}),
        ({"adapter": "nightjar_cinema", "url": "https://www.stressfactory.com/", "venue": "stress-factory-new-brunswick", "place": "New Brunswick", "category": "comedy"}, {"name": "Stress Factory", "neighborhood": "New Brunswick, NJ", "address": "90 Church St, New Brunswick, NJ 08901", "url": "https://www.stressfactory.com/"}),
        ({"adapter": "nightjar_cinema", "url": "https://newyorkcomedyclub.com/calendar", "venue": "new-york-comedy-club-upper-west-side", "place": "Upper West Side", "category": "comedy"}, {"name": "New York Comedy Club Upper West Side", "neighborhood": "Upper West Side", "address": "236 W 78th St, New York, NY 10024", "url": "https://newyorkcomedyclub.com/"}),
        ({"adapter": "nightjar_cinema", "url": "https://newyorkcomedyclub.com/calendar", "venue": "new-york-comedy-club-east-village", "place": "4th Street", "category": "comedy"}, {"name": "New York Comedy Club on 4th Street", "neighborhood": "East Village", "address": "85 E 4th St, New York, NY 10003", "url": "https://newyorkcomedyclub.com/"}),
        ({"adapter": "nightjar_cinema", "url": "https://newyorkcomedyclub.com/calendar", "venue": "new-york-comedy-club", "place": "^New York Comedy Club$", "category": "comedy"}, {"name": "New York Comedy Club", "neighborhood": "Gramercy", "address": "241 E 24th St, New York, NY 10010", "url": "https://newyorkcomedyclub.com/"}),
        ({"adapter": "rockhouse", "url": "https://houseofindependents.com/", "venue": "house-of-independents", "category": "music", "skip": "fill-a-bag|vintage sale|market"}, {"name": "House of Independents", "neighborhood": "Asbury Park, NJ", "address": "572 Cookman Ave, Asbury Park, NJ 07712", "url": "https://houseofindependents.com/"}),
        ({"adapter": "squarespace_events", "url": "https://www.anbealbochtcafe.com/events-programs", "venue": "an-beal-bocht-cafe", "category": "music"}, {"name": "An Béal Bocht Cafe", "neighborhood": "Riverdale, Bronx", "address": "445 W 238th St, Bronx, NY 10463", "url": "https://www.anbealbochtcafe.com/"}),
        ({"adapter": "museum_cards", "label": "jewish museum", "url": "https://thejewishmuseum.org/exhibitions/", "venue": "the-jewish-museum", "card": "href=\"https://thejewishmuseum.org/exhibitions/", "kind": "exhibition", "title": "aria-label=\"(?:On View|Upcoming|Coming Soon), ([^\"]+?), [A-Z][a-z]{2}\\.? \\d"}, {"name": "The Jewish Museum", "neighborhood": "Upper East Side", "address": "1109 5th Ave, New York, NY 10128", "url": "https://thejewishmuseum.org/"}),
        ({"adapter": "museum_cards", "label": "whitney programs", "url": "https://whitney.org/events", "venue": "whitney-museum", "card": "href=\"/events/", "skip": "^exhibition tour"}, {"name": "Whitney Museum of American Art", "neighborhood": "Meatpacking District", "address": "99 Gansevoort St, New York, NY 10014", "url": "https://whitney.org/"}),
        ({"adapter": "museum_cards", "label": "whitney exhibitions", "url": "https://whitney.org/exhibitions", "venue": "whitney-museum", "card": "href=\"/exhibitions/", "kind": "exhibition"}, {"name": "Whitney Museum of American Art", "neighborhood": "Meatpacking District", "address": "99 Gansevoort St, New York, NY 10014", "url": "https://whitney.org/"}),
        ({"adapter": "venuepilot", "accounts": [188], "venue": "the-bitter-end", "site": "https://www.bitterend.com/", "url": "https://www.bitterend.com/"}, {"name": "The Bitter End", "neighborhood": "Greenwich Village", "address": "147 Bleecker St, New York, NY 10012", "url": "https://www.bitterend.com/"}),
        ({"adapter": "live_nation", "url": "https://www.jazz.org/dizzys/", "venue": "dizzys-club"}, {"name": "Dizzy's Club", "neighborhood": "Columbus Circle", "address": "10 Columbus Circle, 5th Floor, New York, NY 10019", "url": "https://www.jazz.org/dizzys/"}),
        ({"adapter": "live_nation", "url": "https://www.redeyeny.com/", "venue": "red-eye-ny"}, {"name": "Red Eye NY", "neighborhood": "Hell's Kitchen", "address": "355 W 41st St, New York, NY 10036", "url": "https://www.redeyeny.com/"}),
        ({"adapter": "tribe_events", "url": "https://www.ucpac.org", "name": "Union County PAC", "venue": "ucpac"}, {"name": "Union County PAC", "neighborhood": "Rahway, NJ", "address": "1601 Irving St, Rahway, NJ 07065", "url": "https://www.ucpac.org/"}),
        ({"adapter": "tribe_events", "url": "https://www.ridgefieldplayhouse.org", "name": "Ridgefield Playhouse", "venue": "ridgefield-playhouse"}, {"name": "Ridgefield Playhouse", "neighborhood": "Ridgefield, CT", "address": "80 East Ridge Rd, Ridgefield, CT 06877", "url": "https://www.ridgefieldplayhouse.org/"}),
        ({"adapter": "ical_feed", "url": "https://awsapi.citywinery.com/feeds/New%20York%20City/events.ics", "venue": "city-winery-new-york", "label": "city winery", "skip": "winery tour|wine tasting|wine class|blending|brunch|private"}, {"name": "City Winery New York", "neighborhood": "Pier 57", "address": "25 11th Ave, New York, NY 10011", "url": "https://citywinery.com/newyork"}),
        ({"adapter": "groundplan_calendar", "url": "https://54below.org/calendar/", "venue": "54-below", "category": "music", "title_categories": [["comedy|stand-?up", "comedy"]]}, {"name": "54 Below", "neighborhood": "Theater District", "address": "254 W 54th St, New York, NY 10019", "url": "https://54below.org/"}),
        ({"adapter": "turntable", "url": "https://tickets.smokejazz.com/", "venue": "smoke-jazz-club", "category": "music"}, {"name": "Smoke Jazz Club", "neighborhood": "Upper West Side", "address": "2751 Broadway, New York, NY 10025", "url": "https://smokejazz.com/"}),
        ({"adapter": "petes_calendar", "url": "https://www.petescandystore.com/calendar", "venue": "petes-candy-store", "category": "music", "skip": "trivia|reading series|open mic|spelling bee|bingo", "title_categories": [["comedy|stand-?up|improv", "comedy"]]}, {"name": "Pete's Candy Store", "neighborhood": "Williamsburg", "address": "709 Lorimer St, Brooklyn, NY 11211", "url": "https://www.petescandystore.com/"}),
        ({"adapter": "eventbrite_organizer", "url": "https://www.eventbrite.com/o/littlefield-18046024060", "venue": "littlefield", "title_categories": [["comedy|stand-?up|podcast|improv", "comedy"], ["party|dancehall|reggae|soca|dj", "party"]]}, {"name": "Littlefield", "neighborhood": "Gowanus", "address": "635 Sackett St, Brooklyn, NY 11217", "url": "https://littlefieldnyc.com/"}),
    ],
    "oklahoma-city": [
        ({'adapter': 'ical_feed', 'url': 'https://calendar.uco.edu/live/ical/events/group/UCO%20Jazz%20Lab', 'venue': 'uco-jazz-lab', 'category': 'music'}, {'name': 'UCO Jazz Lab', 'neighborhood': 'Edmond', 'address': '100 E 5th St, Edmond, OK 73034', 'url': 'https://www.ucojazzlab.com/'}),
        ({'adapter': 'elevent_buttons', 'url': 'https://rodeocinema.org/', 'link': 'https://rodeocinema.org/events/[^\\"/]+/', 'venue': 'rodeo-cinema', 'category': 'film', 'title_categories': [['burlesque|cabaret', 'theater'], ['live jazz|concert', 'music']]}, {'name': 'Rodeo Cinema', 'neighborhood': 'Stockyards City', 'address': '2221 Exchange Ave, Oklahoma City, OK 73108', 'url': 'https://rodeocinema.org/'}),
        ({'adapter': 'venuepilot', 'accounts': [3469], 'venue': 'opolis', 'site': 'https://www.opolis.org/', 'url': 'https://www.opolis.org/events', 'category': 'music'}, {'name': 'Opolis', 'neighborhood': 'Norman', 'address': '113 N Crawford Ave, Norman, OK 73069', 'url': 'https://www.opolis.org/'}),
        ({'adapter': 'tribe_events', 'url': 'https://www.truckyard.com', 'params': {'categories': 'tunes'}, 'pages': 6, 'category': 'music', 'skip': 'happy hour|^trucks$', 'label': 'truck yard', 'places': {'Truck Yard OKC': ['truck-yard-okc', {'name': 'Truck Yard OKC', 'neighborhood': 'Bricktown', 'address': '240 Centennial Dr, Oklahoma City, OK 73104', 'url': 'https://www.truckyard.com'}]}}, None),
        ({'adapter': 'greek', 'url': 'https://www.bricktowncomedy.com/calendar', 'venue': 'bricktown-comedy-club', 'category': 'comedy', 'fill_only': True, 'skip': 'open mic'}, {'name': 'Bricktown Comedy Club', 'neighborhood': 'Bricktown', 'address': '409 E California Ave, Oklahoma City, OK 73104', 'url': 'https://www.bricktowncomedy.com/'}),
        ({'adapter': 'event_pages', 'url': 'https://towertheatreokc.com/events/', 'link': 'https://towertheatreokc\\.com/events/[a-z0-9-]+/?', 'venue': 'tower-theatre-oklahoma-city', 'local_time': True, 'venue_map': {'tower theat': 'tower-theatre-oklahoma-city'}, 'skip_places': '^(tbd|tba|online|virtual)\\b|^(?!tower theat)', 'fill_only': True, 'skip': 'bingo'}, {'name': 'Tower Theatre', 'neighborhood': 'Uptown 23rd', 'address': '425 NW 23rd St, Oklahoma City, OK 73103', 'url': 'https://towertheatreokc.com/'}),
        ({'adapter': 'rockhouse', 'url': 'https://diamondballroom.com/', 'venue': 'diamond-ballroom', 'fill_only': True}, {'name': 'Diamond Ballroom', 'neighborhood': 'South OKC', 'address': '8001 S Eastern Ave, Oklahoma City, OK 73149', 'url': 'https://diamondballroom.com/'}),
        ({"adapter": "prekindle", "url": "https://www.prekindle.com/events/beer-city-music-hall", "venue": "beer-city-music-hall", "category": "music"}, {"name": "Beer City Music Hall", "neighborhood": "Film Row", "address": "1141 NW 2nd St, Oklahoma City, OK 73106", "url": "https://www.beercitymusichall.com/"}),
        ({"adapter": "prekindle", "url": "https://www.prekindle.com/events/ponyboy", "venue": "ponyboy", "category": "music"}, {"name": "Ponyboy", "neighborhood": "Uptown 23rd", "address": "423 NW 23rd St, Oklahoma City, OK 73103", "url": "https://www.ponyboyokc.com/"}),
        ({"adapter": "tribe_events", "url": "https://nationalcowboymuseum.org/", "venue": "national-cowboy-museum", "name": "National Cowboy & Western Heritage Museum", "category": "museum", "skip": "\\btours?\\b|class\\b|classes|workshop|camp\\b|members?\\b|story ?time|toddler|homeschool|sensory|yoga|rental|field trip|birthday|educator|drop-in|family day|kids?\\b|preschool|meditation|virtual|online|closed|gala|donor|volunteer|teen|choose your adventure"}, {"name": "National Cowboy & Western Heritage Museum", "neighborhood": "Persimmon Hill", "address": "1700 NE 63rd St, Oklahoma City, OK 73111", "url": "https://nationalcowboymuseum.org/"}),
        ({"adapter": "museum_cards", "label": "okcmoa", "url": "https://www.okcmoa.com/current-exhibitions/", "venue": "oklahoma-city-museum-of-art", "card": "href=\"https://www.okcmoa.com/visit/events/", "kind": "exhibition"}, {"name": "Oklahoma City Museum of Art", "neighborhood": "Arts District", "address": "415 Couch Dr, Oklahoma City, OK 73102", "url": "https://www.okcmoa.com/"}),
        ({"adapter": "prekindle", "url": "https://www.prekindle.com/events/resonant-head", "venue": "resonant-head"}, {"name": "Resonant Head", "neighborhood": "Capitol Hill", "url": "https://www.resonanthead.com/"}),
        ({"adapter": "live_nation", "url": "https://www.gradys66pub.com/", "venue": "gradys-66-pub", "local_times": True}, {"name": "Grady's 66 Pub", "neighborhood": "Yukon", "address": "444 W Main St, Yukon, OK 73099", "url": "https://www.gradys66pub.com/"}),
        ({"adapter": "wix_events", "url": "https://www.bluedoorokc.com/shows", "venue": "the-blue-door"}, {"name": "The Blue Door", "neighborhood": "Uptown", "address": "2805 N McKinley Ave, Oklahoma City, OK 73106", "url": "https://www.bluedoorokc.com/"}),
    ],
    "philadelphia": [
        ({'adapter': 'heading_cards', 'url': 'https://godfreydaniels.org/upcoming-events/', 'venue': 'godfrey-daniels', 'card': '<a class="small-12 medium-6 large-4 cell event-cta', 'heading': 'span', 'heading_class': 'heading2', 'category': 'music', 'skip': 'open mi[ck]e?|jam\\b|workshop|class\\b'}, {'name': 'Godfrey Daniels', 'neighborhood': 'Bethlehem', 'address': '7 E 4th St, Bethlehem, PA 18015', 'url': 'https://godfreydaniels.org/'}),
        ({'adapter': 'dice_venues', 'label': 'dice elkton music hall', 'url': 'https://dice.fm/venue/', 'venues': ['elkton-music-hall-v9lv'], 'venue': 'elkton-music-hall', 'category': 'music'}, {'name': 'Elkton Music Hall', 'neighborhood': 'Elkton, MD', 'address': '107 North St, Elkton, MD 21921', 'url': 'https://www.elktonmusichall.com/'}),
        ({'adapter': 'tickettailor_box_office', 'url': 'https://www.tickettailor.com/events/harmoniehall', 'venue': 'harmonie-hall', 'category': 'music'}, {'name': 'Harmonie Hall', 'neighborhood': 'Manayunk', 'address': '4372 Fleming St, Philadelphia, PA 19128', 'url': 'https://harmoniehall.com'}),
        ({'adapter': 'rockhouse', 'url': 'https://kungfunecktie.com/events/', 'venue': 'kung-fu-necktie', 'category': 'music', 'skip': 'karaoke'}, {'name': 'Kung Fu Necktie', 'neighborhood': 'Fishtown', 'address': '1250 N Front St, Philadelphia, PA 19122', 'url': 'https://kungfunecktie.com/'}),
        ({'adapter': 'greek', 'url': 'https://milkboyphilly.com/events/', 'venue': 'milkboy-philadelphia', 'category': 'music', 'fill_only': True}, {'name': 'MilkBoy', 'neighborhood': 'Midtown Village', 'address': '1100 Chestnut St, Philadelphia, PA 19107', 'url': 'https://milkboyphilly.com/'}),
        ({'adapter': 'greek', 'url': 'https://undergroundarts.org/events/', 'venue': 'underground-arts', 'place': 'Underground Arts', 'category': 'music', 'fill_only': True}, {'name': 'Underground Arts', 'neighborhood': 'Callowhill', 'address': '1200 Callowhill St, Philadelphia, PA 19123', 'url': 'https://undergroundarts.org/'}),
        ({'adapter': 'greek', 'url': 'https://ardmoremusichall.com/', 'venue': 'ardmore-music-hall', 'category': 'music', 'fill_only': True}, {'name': 'Ardmore Music Hall', 'neighborhood': 'Ardmore', 'address': '23 E Lancaster Ave, Ardmore, PA 19003', 'url': 'https://ardmoremusichall.com/'}),
        ({"adapter": "nightjar_cinema", "url": "https://www.stressfactory.com/", "venue": "stress-factory-valley-forge", "place": "Valley Forge", "category": "comedy"}, {"name": "Stress Factory at Valley Forge Casino", "neighborhood": "King of Prussia", "address": "1160 First Ave, King of Prussia, PA 19406", "url": "https://www.stressfactory.com/"}),
        ({"adapter": "museum_cards", "label": "fabric workshop", "url": "https://fabricworkshopandmuseum.org/events/", "venue": "fabric-workshop-and-museum", "card": "<article>", "title": "<h3><a[^>]*>(.*?)</a>", "skip": "apprentice"}, {"name": "The Fabric Workshop and Museum", "neighborhood": "Chinatown", "address": "1214 Arch St, Philadelphia, PA 19107", "url": "https://fabricworkshopandmuseum.org/"}),
        ({"adapter": "museum_cards", "label": "penn museum", "url": "https://www.penn.museum/calendar", "venue": "penn-museum", "card": "<div class=\"card \">", "title": "<h2[^>]*><span>(.*?)</span>", "skip": "winter break|closed"}, {"name": "Penn Museum", "neighborhood": "University City", "address": "3260 South St, Philadelphia, PA 19104", "url": "https://www.penn.museum/"}),
        ({"adapter": "museum_cards", "label": "pafa", "url": "https://www.pafa.org/museum/exhibitions", "venue": "pafa", "card": "href=\"/museum/exhibitions/", "kind": "exhibition"}, {"name": "Pennsylvania Academy of the Fine Arts", "neighborhood": "Center City", "address": "118-128 N Broad St, Philadelphia, PA 19102", "url": "https://www.pafa.org/"}),
        ({"adapter": "webflow_shows", "url": "https://www.philamoca.org/", "venue": "philamoca", "card": "<a class=\"event", "title": "event__title", "link": "etix\\.com"}, {"name": "PhilaMOCA", "neighborhood": "Callowhill", "address": "531 N 12th St, Philadelphia, PA 19123", "url": "https://www.philamoca.org/"}),
        ({"adapter": "webflow_shows", "url": "https://www.st94.com/upcoming-shows/", "venue": "sellersville-theater", "card": "class=\"card eventCard", "heading": "h3", "link": "etix\\.com", "first_clock": True}, {"name": "Sellersville Theater", "neighborhood": "Sellersville", "address": "24 W Temple Ave, Sellersville, PA 18960", "url": "https://www.st94.com/"}),
        ({"adapter": "rockhouse", "url": "https://johnnybrendas.com/events/", "venue": "johnny-brendas"}, {"name": "Johnny Brenda's", "neighborhood": "Fishtown", "address": "1201 Frankford Ave, Philadelphia, PA 19125", "url": "https://johnnybrendas.com/"}),
        ({"adapter": "live_nation", "url": "https://www.chrisjazzcafe.com/", "venue": "chris-jazz-cafe"}, {"name": "Chris' Jazz Cafe", "neighborhood": "Center City", "address": "1421 Sansom St, Philadelphia, PA 19102", "url": "https://www.chrisjazzcafe.com/"}),
        ({"adapter": "live_nation", "url": "https://philadelphia.heliumcomedy.com/", "category": "comedy", "venue": "helium-philadelphia"}, {"name": "Helium Comedy Club", "neighborhood": "Rittenhouse", "address": "2031 Sansom St, Philadelphia, PA 19103", "url": "https://philadelphia.heliumcomedy.com/"}),
        ({"adapter": "ical_feed", "url": "https://awsapi.citywinery.com/feeds/Philadelphia/events.ics", "venue": "city-winery-philadelphia", "label": "city winery", "skip": "winery tour|wine tasting|wine class|blending|brunch|private"}, {"name": "City Winery Philadelphia", "neighborhood": "Market East", "address": "990 Filbert St, Philadelphia, PA 19107", "url": "https://citywinery.com/philadelphia"}),
    ],
    "pittsburgh": [
        ({'adapter': 'event_pages', 'label': 'row house lawrenceville', 'url': 'https://rowhousecinemas.com/lawrenceville/', 'link': 'https://rowhousecinemas.com/lawrenceville/movies/[^\\"/]+/', 'local_time': True, 'venue': 'row-house-cinema', 'category': 'film', 'trim': '\\s+-\\s+\\d{1,2}/\\d{1,2}/\\d{2}\\s+@.*$'}, {'name': 'Row House Cinema', 'neighborhood': 'Lawrenceville', 'address': '4115 Butler St, Pittsburgh, PA 15201', 'url': 'https://rowhousecinemas.com/lawrenceville/'}),
        ({'adapter': 'event_pages', 'label': 'hollywood theater dormont', 'url': 'https://rowhousecinemas.com/hollywood/', 'link': 'https://rowhousecinemas.com/hollywood/movies/[^\\"/]+/', 'local_time': True, 'venue': 'the-hollywood-theater-dormont', 'category': 'film', 'trim': '\\s+-\\s+\\d{1,2}/\\d{1,2}/\\d{2}\\s+@.*$'}, {'name': 'The Hollywood Theater', 'neighborhood': 'Dormont', 'address': '1449 Potomac Ave, Pittsburgh, PA 15216', 'url': 'https://rowhousecinemas.com/hollywood/'}),
        ({'adapter': 'event_pages', 'label': 'hollywood theater dormont coming soon', 'url': 'https://rowhousecinemas.com/hollywood/coming-soon/', 'link': 'https://rowhousecinemas.com/hollywood/movies/[^\\"/]+/', 'local_time': True, 'venue': 'the-hollywood-theater-dormont', 'category': 'film', 'trim': '\\s+-\\s+\\d{1,2}/\\d{1,2}/\\d{2}\\s+@.*$'}, None),
        ({'adapter': 'wix_gallery_shows', 'url': 'https://www.lamptheatre.org/', 'venue': 'lamp-theatre', 'category': 'music', 'title_categories': [['movie|film', 'film'], ['come from away|musical|play\\b|productions', 'theater'], ['comedy|comedian', 'comedy']]}, {'name': 'The Lamp Theatre', 'neighborhood': 'Irwin', 'address': '222 Main St, Irwin, PA 15642', 'url': 'https://www.lamptheatre.org/'}),
        ({'adapter': 'data_sort_events', 'url': 'https://www.acousticmusicworks.com/pages/events', 'venue': 'acoustic-music-works', 'category': 'music'}, {'name': 'Acoustic Music Works', 'neighborhood': 'South Side', 'address': '1219 Bingham St, Pittsburgh, PA 15203', 'url': 'https://www.acousticmusicworks.com/'}),
        ({'adapter': 'squarespace_events', 'url': 'https://www.theoakstheater.com/upcoming-events', 'venue': 'the-oaks-theater', 'category': 'music', 'skip': 'trivia', 'title_categories': [['cinebrunch|home alone|lampoon|tiffany|lebowski|groundhog day|sleepless in seattle|pretty woman|^ghost$', 'film'], ['greg morton|jeff allen', 'comedy'], ["mystery's most wanted|italian bred", 'theater']]}, {'name': 'The Oaks Theater', 'neighborhood': 'Oakmont', 'address': '310 Allegheny River Blvd, Oakmont, PA 15139', 'url': 'https://www.theoakstheater.com/'}),
        ({'adapter': 'heading_cards', 'url': 'https://crafthousepgh.com/events-shows', 'venue': 'crafthouse-stage-grill', 'card': '<div class="pp-content-post pp-content-grid-post', 'heading': 'span', 'heading_class': 'pp-content-grid-title', 'category': 'music', 'trim': '\\s*∙.*$', 'skip': 'happy hour|bingo|trivia|dueling pianos'}, {'name': 'Crafthouse Stage & Grill', 'neighborhood': 'Whitehall', 'address': '5024 Curry Rd, Pittsburgh, PA 15236', 'url': 'https://crafthousepgh.com/'}),
        ({'adapter': 'heading_cards', 'url': 'https://jergels.com/calendar/', 'venue': 'jergel-s-rhythm-grille', 'card': '<div class="article-block', 'heading': 'h3', 'category': 'music', 'trim': '\\s+-\\s+\\w{3}, \\w+ \\d{1,2}, \\d{4}\\s*$', 'skip': 'wrestling|hunks|vocal (showcase|competition)|dueling pianos'}, {'name': "Jergel's Rhythm Grille", 'neighborhood': 'Warrendale', 'address': '103 Slade Ln, Warrendale, PA 15086', 'url': 'https://jergels.com/'}),
        ({'adapter': 'heading_cards', 'url': 'https://www.thegovernmentcenter.com/event/calendar', 'venue': 'the-government-center', 'card': '<div role="listitem" class="ec-col-item', 'heading': 'div', 'heading_class': 'class="title"', 'category': 'music'}, {'name': 'The Government Center', 'neighborhood': 'North Side', 'address': '715 East St, Pittsburgh, PA 15212', 'url': 'https://www.thegovernmentcenter.com/'}),
        ({"adapter": "tribe_events", "url": "https://carnegiemnh.org", "venue": "carnegie-museum-of-natural-history", "name": "Carnegie Museum of Natural History", "category": "museum", "skip": "workshop|story ?time|santa|class\\b|classes|camp\\b|members?\\b|virtual|toddler|homeschool|scout|sensory|rental|field trip|birthday|educator|drop-in|\\btours?\\b|teen lounge"}, {"name": "Carnegie Museum of Natural History", "neighborhood": "Oakland", "address": "4400 Forbes Ave, Pittsburgh, PA 15213", "url": "https://carnegiemnh.org/"}),
        ({"adapter": "tribe_events", "url": "https://www.heinzhistorycenter.org", "venue": "heinz-history-center", "name": "Heinz History Center", "category": "museum", "skip": "workshop|story ?time|santa|class\\b|classes|camp\\b|members?\\b|virtual|toddler|homeschool|scout|sensory|rental|field trip|birthday|educator|drop-in|\\btours?\\b|day of play"}, {"name": "Heinz History Center", "neighborhood": "Strip District", "address": "1212 Smallman St, Pittsburgh, PA 15222", "url": "https://www.heinzhistorycenter.org/"}),
        ({"adapter": "tribe_events", "url": "https://awaacc.org", "venue": "august-wilson-african-american-cultural-center", "name": "August Wilson African American Cultural Center", "skip": "community day|read to dream|workshop|class\\b|classes"}, {"name": "August Wilson African American Cultural Center", "neighborhood": "Cultural District", "address": "980 Liberty Ave, Pittsburgh, PA 15222", "url": "https://awaacc.org/"}),
        ({"adapter": "rockhouse", "url": "https://thunderbirdmusichall.com/", "venue": "thunderbird-cafe-music-hall", "category": "music"}, {"name": "Thunderbird Cafe & Music Hall", "neighborhood": "Lawrenceville", "address": "4053 Butler St, Pittsburgh, PA 15201", "url": "https://thunderbirdmusichall.com/"}),
        ({"adapter": "tribe_events", "url": "https://www.arcadecomedytheater.com", "venue": "arcade-comedy-theater", "name": "Arcade Comedy Theater", "category": "comedy", "skip": "class\\b|classes|workshop|auditions?"}, {"name": "Arcade Comedy Theater", "neighborhood": "Cultural District", "address": "943 Liberty Ave, Pittsburgh, PA 15222", "url": "https://www.arcadecomedytheater.com/"}),
        ({"adapter": "tribe_events", "url": "https://thestrandtheater.org", "venue": "the-strand-theater-zelienople", "name": "The Strand Theater", "category": "theater"}, {"name": "The Strand Theater", "neighborhood": "Zelienople", "address": "119 N Main St, Zelienople, PA 16063", "url": "https://thestrandtheater.org/"}),
        ({"adapter": "tribe_events", "url": "https://www.warhol.org/", "venue": "the-andy-warhol-museum", "name": "The Andy Warhol Museum", "category": "museum", "skip": "^dandy andy"}, {"name": "The Andy Warhol Museum", "neighborhood": "North Shore", "address": "117 Sandusky St, Pittsburgh, PA 15212", "url": "https://www.warhol.org/"}),
        ({"adapter": "museum_cards", "label": "carnegie museum of art", "url": "https://carnegieart.org/art/whats-on-view/", "venue": "carnegie-museum-of-art", "card": "href=\"https://carnegieart.org/exhibition/", "kind": "exhibition", "title": "^[^\"]*\"[^>]*widont\">(.*?)</a>"}, {"name": "Carnegie Museum of Art", "neighborhood": "Oakland", "address": "4400 Forbes Ave, Pittsburgh, PA 15213", "url": "https://carnegieart.org/"}),
        ({"adapter": "ical_feed", "url": "https://awsapi.citywinery.com/feeds/Pittsburgh/events.ics", "venue": "city-winery-pittsburgh", "label": "city winery", "skip": "winery tour|wine tasting|wine class|blending|brunch|private"}, {"name": "City Winery Pittsburgh", "neighborhood": "Strip District", "address": "1627 Smallman St, Pittsburgh, PA 15222", "url": "https://citywinery.com/pittsburgh"}),
    ],
    "portland": [
        ({'adapter': 'day_heading_lines', 'url': 'https://www.kentonclub.com/', 'venue': 'kenton-club', 'category': 'music', 'hyphen_bill': True, 'skip': '^closed|no show'}, {'name': 'World Famous Kenton Club', 'neighborhood': 'Kenton', 'address': '2025 N Kilpatrick St, Portland, OR 97217', 'url': 'https://www.kentonclub.com/'}),
        ({'adapter': 'ical_feed', 'url': 'https://calendar.google.com/calendar/ical/m59vjhvcv0iflpv2iknoqlmuqo%40group.calendar.google.com/public/basic.ics', 'venue': 'starday-tavern', 'category': 'music', 'skip': 'open mic|karaoke|trivia|bingo|closed'}, {'name': 'Starday Tavern', 'neighborhood': 'Foster-Powell', 'address': '6517 SE Foster Rd, Portland, OR 97206', 'url': 'https://www.stardaytavern.com/'}),
        ({'adapter': 'card_event_text', 'url': 'https://wonderlovepdx.com/event-venue/', 'venue': 'wonderlove', 'category': 'music', 'skip': 'football|karaoke|market|handmade holiday|open mic|trivia|bingo|watch party|brunch'}, {'name': 'Wonderlove', 'neighborhood': 'Central Eastside', 'address': '262 SE Main St, Portland, OR 97214', 'url': 'https://wonderlovepdx.com/'}),
        ({'adapter': 'eventbrite_organizer', 'url': 'https://www.eventbrite.com/o/shanghai-tunnel-underground-bar-venue-112736462551', 'venue': 'shanghai-tunnel', 'category': 'music', 'skip': 'karaoke', 'title_categories': [['\\bdj\\b|symmetry|wubz|goth club|disco', 'party'], ['comedy', 'comedy']], 'trim': '\\s*(?:@|at)\\s*(?:STB|Shanghai Tunnel(?: Bar)?)!?\\s*$'}, {'name': 'Shanghai Tunnel', 'neighborhood': 'Old Town', 'address': '211 SW Ankeny St, Portland, OR 97204', 'url': 'https://www.eventbrite.com/o/shanghai-tunnel-underground-bar-venue-112736462551'}),
        ({'adapter': 'eventbrite_organizer', 'url': 'https://www.eventbrite.com/o/the-six-below-midnight-49863970443', 'venue': 'the-six-below-midnight', 'category': 'music', 'title_categories': [['goth club', 'party']]}, {'name': 'The Six Below Midnight', 'neighborhood': 'Sunnyside', 'address': '3341 SE Belmont St, Portland, OR 97214', 'url': 'https://www.eventbrite.com/o/the-six-below-midnight-49863970443'}),
        ({'adapter': 'eventbrite_organizer', 'url': 'https://www.eventbrite.com/o/kellys-olympian-3225803660', 'venue': 'kellys-olympian', 'category': 'music'}, {'name': "Kelly's Olympian", 'neighborhood': 'Downtown', 'address': '426 SW Washington St, Portland, OR 97204', 'url': 'https://www.kellysolympian.com/'}),
        ({'adapter': 'rockhouse', 'url': 'https://wonderballroom.com/events/', 'venue': 'wonder-ballroom', 'category': 'music', 'fill_only': True}, {'name': 'Wonder Ballroom', 'neighborhood': 'Eliot', 'address': '128 NE Russell St, Portland, OR 97212', 'url': 'https://wonderballroom.com/'}),
        ({'adapter': 'rockhouse', 'url': 'https://hawthornetheatre.com/events/', 'venue': 'hawthorne-theatre', 'category': 'music', 'fill_only': True}, {'name': 'Hawthorne Theatre', 'neighborhood': 'Hawthorne', 'address': '1507 SE César E. Chávez Blvd, Portland, OR 97214', 'url': 'https://hawthornetheatre.com/'}),
        ({"adapter": "live_nation", "url": "https://portland.heliumcomedy.com/", "venue": "helium-comedy-club-portland", "category": "comedy"}, {"name": "Helium Comedy Club", "neighborhood": "Central Eastside", "address": "1510 SE 9th Ave, Portland, OR 97214", "url": "https://portland.heliumcomedy.com/"}),
        ({"adapter": "museum_cards", "label": "portland art museum", "url": "https://portlandartmuseum.org/exhibitions/", "venue": "portland-art-museum", "card": "hover-card ", "kind": "exhibition"}, {"name": "Portland Art Museum", "neighborhood": "Downtown", "address": "1219 SW Park Ave, Portland, OR 97205", "url": "https://portlandartmuseum.org/"}),
        ({"adapter": "ical_feed", "url": "https://laurelthirst.com/music-calendar/", "link": "export-events/all", "venue": "laurelthirst-public-house", "category": "music"}, {"name": "LaurelThirst Public House", "neighborhood": "Kerns", "address": "2958 NE Glisan St, Portland, OR 97232", "url": "https://laurelthirst.com/"}),
        ({"adapter": "squarespace_events", "url": "https://www.albertastreetpub.com/music", "venue": "alberta-street-pub", "category": "music"}, {"name": "Alberta Street Pub", "neighborhood": "Alberta Arts District", "address": "1036 NE Alberta St, Portland, OR 97211", "url": "https://www.albertastreetpub.com/"}),
        ({"adapter": "events_api_list", "url": "https://www.holocene.org/api/events", "venue": "holocene", "site": "https://www.holocene.org/", "category": "music", "skip": "^postponed|^cancel"}, {"name": "Holocene", "neighborhood": "Central Eastside", "address": "1001 SE Morrison St, Portland, OR 97214", "url": "https://www.holocene.org/"}),
        ({"adapter": "etix_venue_page", "url": "https://mississippistudios.com/calendar/", "venue": "polaris-hall", "venue_id": 16900, "category": "music", "skip": "^postponed|^cancel"}, {"name": "Polaris Hall", "neighborhood": "North Portland", "address": "635 N Killingsworth Ct, Portland, OR 97217", "url": "https://www.polarishall.com/"}),
        ({"adapter": "etix_venue_page", "url": "https://mississippistudios.com/calendar/", "venue": "mississippi-studios", "venue_id": 16896, "category": "music", "skip": "^postponed|^cancel"}, {"name": "Mississippi Studios", "neighborhood": "North Portland", "address": "3939 N Mississippi Ave, Portland, OR 97227", "url": "https://mississippistudios.com/"}),
        ({"adapter": "rockhouse", "url": "https://mississippipizza.com/calendar/", "venue": "mississippi-pizza", "skip": "trivia|quiz|bingo|karaoke|chess"}, {"name": "Mississippi Pizza & Atlantis Lounge", "neighborhood": "North Portland", "address": "3552 N Mississippi Ave, Portland, OR 97227", "url": "https://mississippipizza.com/"}),
        ({"adapter": "webflow_shows", "url": "https://app.opendate.io/v/turn-turn-turn-3116?layout=iframe", "venue": "turn-turn-turn", "card": "confirm-card", "heading": "strong", "link": "app\\.opendate\\.io/e/"}, {"name": "Turn! Turn! Turn!", "neighborhood": "Northeast Portland", "address": "8 NE Killingsworth St, Portland, OR 97211", "url": "https://www.turnturnturnpdx.com/"}),
        ({"adapter": "rockhouse", "url": "https://dougfirlounge.com/events/", "venue": "doug-fir"}, {"name": "Doug Fir Lounge", "neighborhood": "Central Eastside", "address": "301 SE Morrison St, Portland, OR 97214", "url": "https://dougfirlounge.com/"}),
        ({"adapter": "greek", "url": "https://www.twilightcafeandbar.com/", "venue": "twilight-cafe"}, {"name": "Twilight Cafe & Bar", "neighborhood": "Southeast Portland", "address": "1420 SE Powell Blvd, Portland, OR 97202", "url": "https://www.twilightcafeandbar.com/"}),
        ({"adapter": "turntable", "url": "https://the1905.turntabletickets.com", "venue": "the-1905", "category": "music"}, {"name": "The 1905", "neighborhood": "North Portland", "address": "830 N Shaver St, Portland, OR 97227", "url": "https://www.the1905jazz.club/"}),
        ({"adapter": "tribe_events", "url": "https://wilfsrestaurant.com", "name": "Wilf's Restaurant & Jazz Bar", "venue": "wilfs"}, {"name": "Wilf's Restaurant & Jazz Bar", "neighborhood": "Old Town", "address": "800 NW 6th Ave, Portland, OR 97209", "url": "https://wilfsrestaurant.com/"}),
    ],
    "salt-lake-city": [
        ({'adapter': 'event_previews', 'url': 'https://powdermountain.com/venues/powder-keg', 'venue': 'powder-keg', 'category': 'music'}, {'name': 'Powder Keg', 'neighborhood': 'Powder Mountain, Eden', 'address': '6965 E Powder Mountain Rd, Eden, UT 84310', 'url': 'https://powdermountain.com/venues/powder-keg'}),
        ({'adapter': 'event_pages', 'label': 'utah symphony and opera', 'url': 'https://utahsymphony.org/schedule/', 'link': 'https://(?:utahsymphony|utahopera)\\.org/event/id/\\d+/', 'local_time': True, 'category': 'music', 'fill_only': True, 'skip': 'finishing touches|rehearsal', 'skip_places': 'carbon high|price, ut', 'venue_map': {'abravanel': 'abravanel-hall', 'capitol theatre': 'janet-quinney-lawson-capitol-theatre'}}, None),
        ({'adapter': 'ticketsauce', 'url': 'https://liquidjoes.ticketsauce.com/', 'venue': 'liquid-joes', 'category': 'music'}, {'name': "Liquid Joe's", 'neighborhood': 'Millcreek', 'address': '1249 E 3300 S, Salt Lake City, UT 84106', 'url': 'https://www.liquidjoes.net'}),
        ({'adapter': 'eventcalendarapp', 'account': 10761, 'widget': '02e112b7-44aa-41fc-9d2d-1d0fe0e960d0', 'url': 'https://velourlive.com/shows', 'venue': 'velour', 'category': 'music', 'skip': 'closed|open[- ]?mic|prep day'}, {'name': 'Velour Live Music Gallery', 'neighborhood': 'Provo', 'address': '135 N University Ave, Provo, UT 84601', 'url': 'https://velourlive.com/'}),
        ({'adapter': 'greek', 'url': 'https://downtown-slc-wiseguyscomedy-com.seatengine.com', 'venue': 'wiseguys-comedy-club-salt-lake-city', 'category': 'comedy', 'skip': 'open mic'}, {'name': 'Wiseguys Comedy Club - Salt Lake City', 'neighborhood': 'Downtown', 'address': '194 S 400 W, Salt Lake City, UT 84101', 'url': 'https://www.wiseguyscomedy.com/'}),
        ({'adapter': 'tix24', 'room': '^kilby court', 'venue': 'kilby-court', 'category': 'music', 'skip': 'karaoke|trivia|bingo|the musical'}, {'name': 'Kilby Court', 'neighborhood': 'Granary District', 'address': '741 S Kilby Ct, Salt Lake City, UT 84101', 'url': 'https://www.kilbycourt.com/'}),
        ({'adapter': 'tix24', 'room': 'urban lounge', 'venue': 'the-urban-lounge', 'category': 'music', 'skip': 'karaoke|trivia|bingo|the musical'}, {'name': 'The Urban Lounge', 'neighborhood': 'East Downtown', 'address': '241 S 500 E, Salt Lake City, UT 84102', 'url': 'https://www.theurbanloungeslc.com/'}),
        ({'adapter': 'tix24', 'room': '^metro music hall', 'venue': 'metro-music-hall', 'category': 'music', 'skip': 'karaoke|trivia|bingo|the musical'}, {'name': 'Metro Music Hall', 'neighborhood': 'Downtown', 'address': '615 W 100 S, Salt Lake City, UT 84101', 'url': 'https://www.metromusichall.com/'}),
        ({'adapter': 'tix24', 'room': 'dlc at quarters', 'venue': 'the-dlc-at-quarters', 'category': 'music', 'skip': 'karaoke|trivia|bingo|the musical'}, {'name': 'The DLC at Quarters', 'neighborhood': 'Downtown', 'address': '5 E 400 S, Salt Lake City, UT 84111'}),
        ({'adapter': 'tix24', 'room': '^international bar', 'venue': 'international-bar', 'category': 'music', 'skip': 'karaoke|trivia|bingo|the musical'}, {'name': 'International Bar', 'neighborhood': 'Downtown', 'address': '342 S State St, Salt Lake City, UT 84111', 'url': 'https://www.internationalbarslc.com/'}),
        ({'adapter': 'heading_cards', 'url': 'https://soundwellslc.com/events', 'venue': 'soundwell', 'card': '<div class="event-wrapper"', 'heading_class': 'class="event-name"', 'category': 'music'}, {'name': 'Soundwell', 'neighborhood': 'Downtown', 'address': '149 W 200 S, Salt Lake City, UT 84101', 'url': 'https://soundwellslc.com/'}),
        ({"adapter": "tribe_events", "url": "https://thepearlonmain.com", "venue": "the-pearl-on-main", "name": "The Pearl on Main", "category": "music", "skip": "church"}, {"name": "The Pearl on Main", "neighborhood": "Midvale", "address": "7711 S Main St, Midvale, UT 84047", "url": "https://thepearlonmain.com/"}),
        ({"adapter": "museum_cards", "label": "utah moca", "url": "https://utahmoca.org/exhibitions/", "venue": "utah-moca", "card": "href=\"https://utahmoca.org/exhibition/", "kind": "exhibition"}, {"name": "Utah Museum of Contemporary Art", "neighborhood": "Downtown", "address": "20 S West Temple, Salt Lake City, UT 84101", "url": "https://utahmoca.org/"}),
        ({"adapter": "tribe_events", "url": "https://umfa.utah.edu/", "venue": "utah-museum-of-fine-arts", "name": "Utah Museum of Fine Arts", "category": "museum", "skip": "once upon|pilates|kumihimo|creative aging|families|member|educators?"}, {"name": "Utah Museum of Fine Arts", "neighborhood": "University of Utah", "address": "410 Campus Center Dr, Salt Lake City, UT 84112", "url": "https://umfa.utah.edu/"}),
        ({"adapter": "tribe_events", "url": "https://aceshighsaloon.com", "name": "Aces High Saloon", "venue": "aces-high-saloon"}, {"name": "Aces High Saloon", "neighborhood": "South Salt Lake", "address": "1588 S State St, Salt Lake City, UT 84115", "url": "https://aceshighsaloon.com/"}),
    ],
    "san-diego": [
        ({'adapter': 'calendar_popup_pages', 'label': 'cygnet theatre', 'url': 'https://cygnettheatre.org/', 'link': 'https://cygnettheatre.org/show/[^\\"]+/', 'venue': 'cygnet-theatre', 'category': 'theater'}, {'name': 'Cygnet Theatre at The Joan', 'neighborhood': 'Liberty Station', 'address': '2880 Roosevelt Rd, San Diego, CA 92106', 'url': 'https://cygnettheatre.org/'}),
        ({'adapter': 'conrad_cards', 'url': 'https://theconrad.org/events', 'venue': 'baker-baum-concert-hall', 'category': 'music', 'rooms': {'baker-baum': 'baker-baum-concert-hall', '\\bjai\\b': ['the-jai', {'name': 'The JAI at The Conrad', 'neighborhood': 'La Jolla', 'address': '7600 Fay Ave, La Jolla, CA 92037', 'url': 'https://theconrad.org/'}]}, 'title_categories': [['great barrier reef|world of frogs|big cats|hidden worlds|the wild blue', 'other'], ['circa|nogravity|eight to the barre|tango', 'theater']]}, {'name': 'Baker-Baum Concert Hall (The Conrad)', 'neighborhood': 'La Jolla', 'address': '7600 Fay Ave, La Jolla, CA 92037', 'url': 'https://theconrad.org/'}),
        ({'adapter': 'wp_block_events', 'url': 'https://museumofmakingmusic.org/upcoming-events/', 'venue': 'museum-of-making-music', 'category': 'music', 'classes': 'event_category-(?:concerts|adult-ensembles)'}, {'name': 'Museum of Making Music', 'neighborhood': 'Carlsbad', 'address': '5790 Armada Dr, Carlsbad, CA 92008', 'url': 'https://museumofmakingmusic.org/'}),
        ({'adapter': 'tribe_events', 'url': 'https://www.humphreysbackstagelive.com', 'venue': 'humphreys-backstage-live', 'name': 'Humphreys Backstage Live', 'category': 'music', 'fill_only': True, 'skip': '^closed$|closed$|no live music'}, {'name': 'Humphreys Backstage Live', 'neighborhood': 'Shelter Island', 'address': '2241 Shelter Island Dr, San Diego, CA 92106', 'url': 'https://www.humphreysbackstagelive.com/'}),
        ({'adapter': 'greek', 'url': 'https://musicboxsd.com/', 'venue': 'music-box-san-diego', 'category': 'music', 'fill_only': True}, {'name': 'Music Box', 'neighborhood': 'Little Italy', 'address': '1337 India St, San Diego, CA 92101', 'url': 'https://musicboxsd.com/'}),
        ({"adapter": "museum_cards", "label": "san diego museum of art", "url": "https://www.sdmart.org/exhibitions/", "venue": "san-diego-museum-of-art", "card": "href=\"https://www.sdmart.org/exhibition/", "kind": "exhibition"}, {"name": "The San Diego Museum of Art", "neighborhood": "Balboa Park", "address": "1450 El Prado, San Diego, CA 92101", "url": "https://www.sdmart.org/"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["the-che-cafe-collective-3omvx"], "venue": "the-che-cafe-collective"}, {"name": "The Che Cafe Collective", "neighborhood": "La Jolla", "address": "3035 Theatre District Drive, La Jolla, California 92093", "url": "https://dice.fm/venue/the-che-cafe-collective-3omvx"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["the-banshee-eo5d6"], "venue": "the-banshee"}, {"name": "The Banshee", "neighborhood": "San Diego", "address": "3519 El Cajon Boulevard, San Diego, California 92104", "url": "https://dice.fm/venue/the-banshee-eo5d6"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["salvatores-nightclub-92gbd"], "venue": "salvatore-s-nightclub"}, {"name": "Salvatore's Nightclub", "neighborhood": "San Diego", "address": "750 Front Street, San Diego, California 92101", "url": "https://dice.fm/venue/salvatores-nightclub-92gbd"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["quartyard-7lm7"], "venue": "quartyard"}, {"name": "Quartyard", "neighborhood": "San Diego", "address": "1301 Market St, San Diego, CA 92101", "url": "https://dice.fm/venue/quartyard-7lm7"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["phantom-nightclub-l8n2p"], "venue": "phantom-nightclub"}, {"name": "Phantom Nightclub", "neighborhood": "San Diego", "address": "1014 5th Avenue #140, San Diego, California 92101", "url": "https://dice.fm/venue/phantom-nightclub-l8n2p"}),
        ({"adapter": "dice_venues", "label": "dice.fm venue", "url": "https://dice.fm/venue/", "venues": ["3oz-dive-club-v33yg"], "venue": "3oz-dive-club"}, {"name": "3OZ Dive Club", "neighborhood": "San Diego", "address": "1060 Garnet Avenue, San Diego, California 92109", "url": "https://dice.fm/venue/3oz-dive-club-v33yg"}),
        ({"adapter": "turntable", "url": "https://loulous.turntabletickets.com", "venue": "lou-lous-jungle-room", "category": "music"}, {"name": "Lou Lou's Jungle Room", "neighborhood": "North Park", "address": "2223 El Cajon Blvd, San Diego, CA 92104", "url": "https://www.loulousclub.com/"}),
        ({"adapter": "squarespace_events", "url": "https://www.pourhouseoceanside.com/events", "venue": "pour-house-oceanside"}, {"name": "The Pour House", "neighborhood": "Oceanside", "address": "1903 S Coast Hwy, Oceanside, CA 92054", "url": "https://www.pourhouseoceanside.com/"}),
    ],
    "st-louis": [
        ({'adapter': 'eventbrite_organizer', 'url': 'https://www.eventbrite.com/o/ste-genevieve-music-114799684711', 'venue': 'midnight-slip', 'category': 'music', 'place': 'genevieve', 'skip': 'open mic|workshop|membership'}, {'name': 'Midnight Slip', 'neighborhood': 'Ste. Genevieve', 'address': '9 N Main St, Ste. Genevieve, MO 63670', 'url': 'https://midnightslip.com/'}),
        ({'adapter': 'alamo', 'label': 'alamo st. louis', 'category': 'film', 'url': 'https://drafthouse.com/s/mother/v2/schedule/market/st-louis', 'site': 'https://drafthouse.com/st-louis', 'venue': 'alamo-city-foundry'}, {'name': 'Alamo Drafthouse City Foundry', 'neighborhood': 'Midtown', 'address': '3765 Foundry Way, St. Louis, MO 63110', 'url': 'https://drafthouse.com/st-louis'}),
        ({'adapter': 'event_pages', 'label': 'hi-pointe theatre', 'url': 'https://hipointetheatre.org/', 'link': 'https://hipointetheatre.org/movies/[^\\"/]+/', 'local_time': True, 'venue': 'hi-pointe-theatre', 'category': 'film', 'trim': '\\s+-\\s+\\d{1,2}/\\d{1,2}/\\d{2}\\s+@.*$'}, {'name': 'Hi-Pointe Theatre', 'neighborhood': 'Hi-Pointe', 'address': '1005 McCausland Ave, St. Louis, MO 63117', 'url': 'https://hipointetheatre.org/'}),
        ({'adapter': 'event_pages', 'label': 'hi-pointe theatre coming soon', 'url': 'https://hipointetheatre.org/coming-soon/', 'link': 'https://hipointetheatre.org/movies/[^\\"/]+/', 'local_time': True, 'venue': 'hi-pointe-theatre', 'category': 'film', 'trim': '\\s+-\\s+\\d{1,2}/\\d{1,2}/\\d{2}\\s+@.*$'}, None),
        ({'adapter': 'rockhouse', 'url': 'https://thegoldenrecord.live/events/', 'venue': 'the-golden-record', 'category': 'music'}, {'name': 'The Golden Record', 'neighborhood': 'Cherokee Street', 'address': '2720 Cherokee St, St. Louis, MO 63118', 'url': 'https://thegoldenrecord.live'}),
        ({'adapter': 'tribe_events', 'url': 'https://www.thefocalpoint.org/', 'venue': 'the-focal-point', 'category': 'music'}, {'name': 'The Focal Point', 'neighborhood': 'Maplewood', 'address': '2720 Sutton Blvd, Maplewood, MO 63143', 'url': 'https://www.thefocalpoint.org'}),
        ({'adapter': 'broadway_oyster', 'url': 'https://www.broadwayoysterbar.com/musicsched.html', 'venue': 'broadway-oyster-bar', 'category': 'music'}, {'name': 'Broadway Oyster Bar', 'neighborhood': 'Downtown', 'address': '736 S Broadway, St. Louis, MO 63102', 'url': 'https://www.broadwayoysterbar.com'}),
        ({'adapter': 'calendar_events_var', 'url': 'https://www.bluestrawberrystl.com/music', 'venue': 'blue-strawberry', 'category': 'music', 'skip': 'karaoke|trivia|open mic night$'}, {'name': 'Blue Strawberry', 'neighborhood': 'Central West End', 'address': '364 N Boyle Ave, St. Louis, MO 63108', 'url': 'https://www.bluestrawberrystl.com'}),
        ({'adapter': 'carbonhouse_venue', 'label': 'jazz st. louis', 'url': 'https://www.metrotix.com/events/venue/jazz-st-louis', 'link': 'https://www\\.metrotix\\.com/events/detail/jsl-[a-z0-9-]+', 'venue': 'jazz-st-louis', 'category': 'music'}, {'name': 'Jazz St. Louis (Ferring Jazz Bistro)', 'neighborhood': 'Grand Center', 'address': '3536 Washington Ave, St. Louis, MO 63103', 'url': 'https://jazzstl.org'}),
        ({'adapter': 'heading_cards', 'url': 'https://www.offbroadwaystl.com/shows', 'venue': 'off-broadway', 'card': 'role="listitem" class="uui-layout88_item', 'drop': 'Doors:</div>\\s*<div[^>]*>[^<]*</div>', 'category': 'music'}, {'name': 'Off Broadway', 'neighborhood': 'Benton Park', 'address': '3509 Lemp Ave, St. Louis, MO 63118', 'url': 'https://www.offbroadwaystl.com/'}),
        ({'adapter': 'tribe_events', 'url': 'https://blueberryhill.com', 'venue': 'blueberry-hill-duck-room', 'name': 'Blueberry Hill Duck Room', 'category': 'music', 'skip': 'trivia|dart|karaoke|tournament|league|gin and gems'}, {'name': 'Blueberry Hill Duck Room', 'neighborhood': 'The Loop', 'address': '6504 Delmar Blvd, University City, MO 63130', 'url': 'https://blueberryhill.com/'}),
        ({"adapter": "tribe_events", "url": "https://theimprovshop.com", "venue": "the-improv-shop", "name": "The Improv Shop", "category": "comedy", "skip": "class\\b|classes|workshop|level \\d|jam\\b"}, {"name": "The Improv Shop", "neighborhood": "The Grove", "address": "3960 Chouteau Ave, St. Louis, MO 63110", "url": "https://theimprovshop.com/"}),
        ({"adapter": "tribe_events", "url": "https://www.slam.org/", "venue": "saint-louis-art-museum", "name": "Saint Louis Art Museum", "category": "museum", "skip": "drop-in|free fridays|let.s talk|members?\\b|\\btours?\\b|closed"}, {"name": "Saint Louis Art Museum", "neighborhood": "Forest Park", "address": "1 Fine Arts Dr, St. Louis, MO 63110", "url": "https://www.slam.org/"}),
        ({"adapter": "rockhouse", "url": "https://oldrockhouse.com/old-rockhouse-events/", "venue": "old-rock-house", "skip": "trivia|bingo|private"}, {"name": "Old Rock House", "neighborhood": "Chouteau's Landing", "address": "1200 S 7th St, St. Louis, MO 63104", "url": "https://oldrockhouse.com/"}),
        ({"adapter": "rockhouse", "url": "https://oldrockhouse.com/the-sovereign-events/", "venue": "the-sovereign", "skip": "trivia|bingo|private"}, {"name": "The Sovereign", "neighborhood": "Chouteau's Landing", "url": "https://oldrockhouse.com/thesovereign/"}),
        ({"adapter": "webflow_shows", "url": "https://www.redflagstl.com/", "venue": "red-flag", "card": "uui-layout88_item w-dyn-item", "title": "uui-heading-xxsmall-2"}, {"name": "Red Flag", "neighborhood": "Midtown", "address": "3040 Locust St, St. Louis, MO 63103", "url": "https://www.redflagstl.com/"}),
        ({"adapter": "squarespace_events", "url": "https://www.popsrocks.com/concerts", "venue": "pops"}, {"name": "Pop's", "neighborhood": "Sauget, IL", "address": "1403 Mississippi Ave, Sauget, IL 62201", "url": "https://www.popsrocks.com/"}),
        ({"adapter": "ical_feed", "url": "https://awsapi.citywinery.com/feeds/St.%20Louis/events.ics", "venue": "city-winery-st-louis", "label": "city winery", "skip": "winery tour|wine tasting|wine class|blending|brunch|private"}, {"name": "City Winery St. Louis", "neighborhood": "Midtown", "address": "3730 Foundry Way, St. Louis, MO 63110", "url": "https://citywinery.com/stlouis"}),
    ],
    "washington-dc": [
        ({'adapter': 'alamo', 'label': 'alamo northern virginia', 'category': 'film', 'url': 'https://drafthouse.com/s/mother/v2/schedule/market/northern-virginia', 'site': 'https://drafthouse.com/northern-virginia', 'venue': 'alamo-woodbridge', 'cinemas': {'Loudoun': 'alamo-loudoun', 'Woodbridge': 'alamo-woodbridge'}}, {'name': 'Alamo Drafthouse Woodbridge', 'neighborhood': 'Woodbridge', 'address': '15200 Potomac Town Pl, Suite 100, Woodbridge, VA 22191', 'url': 'https://drafthouse.com/northern-virginia'}),
        ({'adapter': 'squarespace_events', 'url': 'https://www.hankdietles.net/', 'venue': 'hank-dietles', 'category': 'music', 'skip': 'open mic|open jam|sit-in jam'}, {'name': "Hank Dietle's Tavern", 'neighborhood': 'Rockville', 'address': '11010 Rockville Pike, Rockville, MD 20852', 'url': 'https://www.hankdietles.net'}),
        ({'adapter': 'eventbrite_organizer', 'url': 'https://www.eventbrite.com/o/galactic-panther-art-gallery-43341158153', 'venue': 'galactic-panther', 'category': 'music', 'place': 'alexandria', 'drop': '^live mu[sc]+i[cs]?:\\s*', 'skip': 'open mic'}, {'name': 'Galactic Panther', 'neighborhood': 'Old Town Alexandria', 'address': '1303 King St, Alexandria, VA 22314', 'url': 'https://www.galacticpanther.com'}),
        ({'adapter': 'seatengine', 'url': 'https://dcimprov-com.seatengine.com/events', 'venue': 'improv-comedy-club-dc', 'category': 'comedy', 'skip': 'open[- ]?mic', 'fill_only': True}, {'name': 'DC Improv', 'neighborhood': 'Dupont Circle', 'address': '1140 Connecticut Ave NW, Washington, DC 20036', 'url': 'https://www.dcimprov.com/'}),
        ({'adapter': 'heading_cards', 'url': 'https://www.blackcatdc.com/schedule.html', 'venue': 'black-cat', 'card': '<div class="show"', 'heading': 'h1', 'clock': 'Doors at (\\d{1,2})(?::(\\d\\d))?', 'category': 'music', 'fill_only': True, 'skip': "trivia|karaoke|expo|rock'n'shop|mortified"}, {'name': 'Black Cat', 'neighborhood': 'U Street', 'address': '1811 14th St NW, Washington, DC 20009', 'url': 'https://www.blackcatdc.com/'}),
        ({'adapter': 'heading_cards', 'url': 'https://live.thehamiltondc.com/calendar/', 'venue': 'the-hamilton', 'card': '<div class="detail_seetickets_image"', 'heading': 'h1', 'category': 'music'}, {'name': 'The Hamilton', 'neighborhood': 'Downtown', 'address': '600 14th St NW, Washington, DC 20005', 'url': 'https://live.thehamiltondc.com/'}),
        ({'adapter': 'heading_cards', 'url': 'https://songbyrddc.com/events/', 'venue': 'songbyrd', 'card': '<div class="event_listing ', 'heading': 'h3', 'category': 'music', 'fill_only': True, 'skip': 'trivia|discusses|book club'}, {'name': 'Songbyrd Music House', 'neighborhood': 'Union Market', 'address': '540 Penn St NE, Washington, DC 20002', 'url': 'https://songbyrddc.com/'}),
        ({"adapter": "museum_cards", "label": "phillips collection", "url": "https://www.phillipscollection.org/events", "venue": "the-phillips-collection", "card": "class=\"card flex-layout__item"}, {"name": "The Phillips Collection", "neighborhood": "Dupont Circle", "address": "1600 21st St NW, Washington, DC 20009", "url": "https://www.phillipscollection.org/"}),
        ({"adapter": "webflow_shows", "url": "https://www.pieshopdc.com/shows", "venue": "pie-shop", "card": "uui-layout88_item w-dyn-item", "title": "uui-heading-xxsmall-2"}, {"name": "Pie Shop", "neighborhood": "H Street", "address": "1339 H St NE, Washington, DC 20002", "url": "https://www.pieshopdc.com/"}),
        ({"adapter": "live_nation", "url": "https://www.tigresdelanoche.com/calendar", "venue": "tigres-de-la-noche"}, {"name": "Tigres de la Noche", "neighborhood": "Union Market", "address": "405 Morse St NE, Washington, DC 20002", "url": "https://www.tigresdelanoche.com/"}),
    ],
    "tucson": [
        ({"adapter": "regex_cards", "url": "https://www.thegaslighttheatre.com/", "card": 'data-hook="title"', "title": "^[^>]*>([^<]+)</a>", "date": r'short-date"[^>]*>\w{3}, ([^<]+)', "link": 'href="([^"]+)"', "venue": "gaslight-theatre-tucson", "category": "music", "trim": r"\s*\*Endorsed.*$"}, {"name": "The Gaslight Theatre", "neighborhood": "East Tucson", "address": "7010 E Broadway Blvd, Tucson, AZ 85710", "url": "https://www.thegaslighttheatre.com/"}),
        ({'adapter': 'hotel_congress', 'url': 'https://hotelcongress.com/calendar/', 'venue': 'club-congress', 'category': 'music', 'rooms': {'club-congress': 'club-congress', 'the-century-room': ['century-room', {'name': 'The Century Room', 'neighborhood': 'Downtown Tucson', 'address': '311 E Congress St, Tucson, AZ 85701', 'url': 'https://hotelcongress.com/venues/centuryroom'}], 'plaza-stage': ['hotel-congress-plaza', {'name': 'Hotel Congress Plaza Stage', 'neighborhood': 'Downtown Tucson', 'address': '311 E Congress St, Tucson, AZ 85701', 'url': 'https://hotelcongress.com'}]}, 'title_categories': [['storytelling', 'theater']]}, {'name': 'Club Congress', 'neighborhood': 'Downtown Tucson', 'address': '311 E Congress St, Tucson, AZ 85701', 'url': 'https://hotelcongress.com'}),
        ({'adapter': 'tickettailor_box_office', 'url': 'https://www.tickettailor.com/events/groundworkstucson', 'venue': 'groundworks-tucson', 'category': 'music'}, {'name': 'Groundworks', 'neighborhood': 'Tucson', 'address': '2919 E Grant Rd, Tucson, AZ 85716', 'url': 'https://www.groundworkstucson.com'}),
    ],
    "providence": [
        ({'adapter': 'odeum_events', 'url': 'https://www.greenwichodeum.com/', 'venue': 'greenwich-odeum', 'category': 'music', 'title_categories': [['classic films|wonderful life', 'film'], ['christopher titus|poundstone|hofstetter|italian bred', 'comedy']]}, {'name': 'Greenwich Odeum', 'neighborhood': 'East Greenwich', 'address': '59 Main St, East Greenwich, RI 02818', 'url': 'https://www.greenwichodeum.com'}),
        ({"adapter": "squarespace_events", "url": "https://as220.org/calendar", "venue": "as220"}, {"name": "AS220", "neighborhood": "Providence", "address": "95 Mathewson St, Providence, RI 02903", "url": "https://as220.org/"}),
        ({"adapter": "rockhouse", "url": "https://themetri.com/events/", "venue": "the-met-pawtucket"}, {"name": "The Met", "neighborhood": "Pawtucket", "address": "1005 Main St, Pawtucket, RI 02860", "url": "https://themetri.com/"}),
    ],
    "honolulu": [
        ({"adapter": "regex_cards", "url": "https://www.hawaiitheatre.com/upcoming-events/", "card": '<article class="xdgp-event-card', "title": 'xdgp-event-card__title">(.*?)</p>', "date": 'xdgp-event-card__dates">([^<]+)', "link": 'class="xdgp-event-card__image" href="([^"]+)"', "venue": "hawaii-theatre", "category": "music", "fill_only": True, "uncaps": True, "skip": "pageant|tour of", "trim": r"\s+20\d\d$", "title_categories": [["hasan|comedy|zarna|aaron chen|tig notaro|jason cheny|nurse john|brad williams|henry cho", "comedy"], ["movie", "film"], ["panto|heist|sedaris|magic", "theater"]]}, {"name": "Hawaii Theatre", "neighborhood": "Downtown Honolulu", "address": "1130 Bethel St, Honolulu, HI 96813", "url": "https://www.hawaiitheatre.com/"}),
    ],
    "charleston": [
        ({"adapter": "regex_cards", "url": "https://charlestonstage.com/", "card": '<div class="show-card">', "title": "<h3>(.*?)</h3>", "date": 'show-dates">([^<]+)', "link": 'class="btn btn-blue" href="([^"]+)"', "venue": "dock-street-theatre", "category": "theater"}, {"name": "Dock Street Theatre", "neighborhood": "French Quarter", "address": "135 Church St, Charleston, SC 29401", "url": "https://charlestonstage.com/"}),
        ({"adapter": "regex_cards", "url": "https://puretheatre.org/", "card": '<div class="et_pb_text_inner">', "title": "<h2[^>]*>(.*?)</h2>", "date": r"((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2}) (?:–|&#8211;|&ndash;|-)", "venue": "pure-theatre", "category": "theater"}, {"name": "PURE Theatre", "neighborhood": "Cannonborough", "address": "134 Cannon St, Charleston, SC 29403", "url": "https://puretheatre.org/"}),
    ],
    "jacksonville": [
        ({"adapter": "regex_cards", "url": "https://www.alhambrajax.com/", "card": '<div class="show-masonry__body">', "title": "<h4[^>]*>(.*?)</h4>", "date": "<label>([^<]+)</label>", "link": 'href="(https://sales[^"]+)"', "venue": "alhambra-theatre", "category": "theater", "title_categories": [["nye|new year", "party"], ["elvis|concert|tribute", "music"]]}, {"name": "Alhambra Theatre & Dining", "neighborhood": "Southside", "address": "12000 Beach Blvd, Jacksonville, FL 32246", "url": "https://www.alhambrajax.com/"}),
    ],
    "albany": [
        ({"adapter": "regex_cards", "url": "https://www.troymusichall.org/events/?searchType=0&searchVenue=1&listType=0&strt=1&show=15", "more_urls": ["https://www.troymusichall.org/events/?searchType=0&searchVenue=1&listType=0&strt=16&show=15"], "delay": 10, "card": '<div class="show-item-details">', "title": 'show-title">(.*?)</div>', "date": r'class="month">([^<]+)</span>\s*<span class="day">([^<]+)', "time": 'class="time">([^<]+)', "link": 'show-title"><a href="([^"]+)', "venue": "troy-savings-bank-music-hall", "category": "music", "fill_only": True, "skip": "bridge lesson|registration|tour of the"}, {"name": "Troy Savings Bank Music Hall", "neighborhood": "Downtown Troy", "address": "30 Second St, Troy, NY 12180", "url": "https://www.troymusichall.org/"}),
        ({"adapter": "regex_cards", "url": "https://theegg.org/events", "card": '<div class="h-full flex flex-col lg:items-start', "title": '<p class="h4 text-balance[^>]*>(.*?)</p>', "date": r"<p>(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day, ([A-Z][a-z]+ \d+)", "time": r"Show (\d+:\d\d[ap]m)", "link": 'href="(/events/[^"]+)"', "venue": "the-egg", "category": "music", "skip": "for school|open house", "title_categories": [["ballet|theatre|dance|greeking out", "theater"]]}, {"name": "The Egg", "neighborhood": "Empire State Plaza", "address": "Empire State Plaza, Albany, NY 12223", "url": "https://theegg.org/"}),
        ({"adapter": "greek", "url": "https://www.caffelena.org/events/", "venue": "caffe-lena", "category": "music", "skip": "^closed|open mic|jam session|workshop"}, {"name": "Caffè Lena", "neighborhood": "Saratoga Springs", "address": "47 Phila St, Saratoga Springs, NY 12866", "url": "https://www.caffelena.org/"}),
    ],
    "portland-me": [
        ({"adapter": "tribe_events", "url": "https://onelongfellowsquare.com", "venue": "one-longfellow-square", "category": "music", "skip": "open mic|peeping pass", "title_categories": [["lebowski", "film"]]}, {"name": "One Longfellow Square", "neighborhood": "West End", "address": "181 State St, Portland, ME 04101", "url": "https://onelongfellowsquare.com/"}),
        ({"adapter": "tribe_events", "url": "https://www.portlandstage.org", "venue": "portland-stage", "category": "theater", "skip": "script club|discussion|audition"}, {"name": "Portland Stage", "neighborhood": "Arts District", "address": "25A Forest Ave, Portland, ME 04101", "url": "https://www.portlandstage.org/"}),
    ],
    "albuquerque": [
        ({"adapter": "regex_cards", "url": "https://lensic.org/events/", "more_urls": ["https://lensic.org/events/page/2/", "https://lensic.org/events/page/3/", "https://lensic.org/events/page/4/", "https://lensic.org/events/page/5/", "https://lensic.org/events/page/6/"], "card": "<div class='c-col c-event-card", "title": "c-card__title'>(.*?)</h3>", "date": '<time datetime="([^" ]+)', "time": r"(\d{1,2}:\d\d [AP]M)\s*</time>", "link": 'href="([^"]+)"', "label": "lensic", "category": "music", "fill_only": True, "skip": "lecture|gala|school", "rooms": [["c-card__location'>(?:(?!</div>).)*Lensic Performing", ["lensic-performing-arts-center", {"name": "Lensic Performing Arts Center", "neighborhood": "Downtown Santa Fe", "address": "211 W San Francisco St, Santa Fe, NM 87501", "url": "https://lensic.org/"}]], ["c-card__location'>(?:(?!</div>).)*St Francis Auditorium", ["st-francis-auditorium", {"name": "St. Francis Auditorium", "neighborhood": "Downtown Santa Fe", "address": "107 W Palace Ave, Santa Fe, NM 87501", "url": "https://lensic.org/"}]]], "title_categories": [["movie|film", "film"], ["zoltan kaszas|chris fleming|trae crowder|atsuko|comedy|comedian", "comedy"], ["met:|opera|ballet|dance|national theatre|nutcracker|acrobats|fanciulla|silent night|manon|otello|parsifal|golden boy|hay fever|motive and the cue|guillermo and ida|alice in wonderland|cried wolf", "theater"]]}, None),
        ({"adapter": "greek", "url": "https://ampconcerts.org/", "label": "amp concerts", "category": "music", "places": {"423 Central Ave": ["kimo-theatre", {"name": "KiMo Theatre", "neighborhood": "Downtown Albuquerque", "address": "423 Central Ave NW, Albuquerque, NM 87102", "url": "https://ampconcerts.org/"}], "2791 Agua Fria": ["tumbleroot", {"name": "Tumbleroot Brewery & Distillery", "neighborhood": "Agua Fria", "address": "2791 Agua Fria St, Santa Fe, NM 87507", "url": "https://www.tumblerootbreweryanddistillery.com/"}], "401 Old Santa Fe": ["san-miguel-chapel", {"name": "San Miguel Chapel", "neighborhood": "Downtown Santa Fe", "address": "401 Old Santa Fe Trail, Santa Fe, NM 87501", "url": "https://ampconcerts.org/"}], "708 1st": ["fusion-albuquerque", {"name": "FUSION", "neighborhood": "Downtown Albuquerque", "address": "708 1st St NW, Albuquerque, NM 87102", "url": "https://ampconcerts.org/"}], "1025 Broadway": ["south-broadway-cultural-center", {"name": "South Broadway Cultural Center", "neighborhood": "South Broadway", "address": "1025 Broadway Blvd SE, Albuquerque, NM 87102", "url": "https://ampconcerts.org/"}], "966 Old Church": ["old-san-ysidro-church", {"name": "Old San Ysidro Church", "neighborhood": "Corrales", "address": "966 Old Church Rd, Corrales, NM 87048", "url": "https://ampconcerts.org/"}]}}, None),
        ({"adapter": "squarespace_events", "url": "https://www.ccasantafe.org/calendar", "venue": "cca-santa-fe", "category": "music", "skip": "opening night|reception|workshop", "title_categories": [["film|movie|trip to the moon", "film"]]}, {"name": "Center for Contemporary Arts", "neighborhood": "Museum Hill", "address": "1050 Old Pecos Trail, Santa Fe, NM 87505", "url": "https://www.ccasantafe.org/"}),
    ],
    "richmond": [
        ({"adapter": "rockhouse", "url": "https://thebroadberry.com/events/", "label": "broadberry", "category": "music", "fill_only": True, "skip": "trivia|karaoke", "rooms": {"/the-broadberry[^/]*/richmond": ["the-broadberry", {"name": "The Broadberry", "neighborhood": "Scott's Addition", "address": "2729 W Broad St, Richmond, VA 23220", "url": "https://thebroadberry.com/"}], "/richmond-music-hall/": ["richmond-music-hall", {"name": "Richmond Music Hall", "neighborhood": "Downtown Richmond", "address": "623 E Main St, Richmond, VA 23219", "url": "https://thebroadberry.com/richmond-music-hall/"}]}}, None),
        ({"adapter": "greek", "url": "https://thecanalclub.com/events/", "venue": "canal-club", "category": "music", "fill_only": True}, {"name": "The Canal Club", "neighborhood": "Shockoe Bottom", "address": "1545 E Cary St, Richmond, VA 23219", "url": "https://thecanalclub.com/"}),
        ({"adapter": "squarespace_events", "url": "https://www.firehousetheatre.org/events", "venue": "firehouse-theatre", "category": "theater", "skip": "bagels|workshop", "trim": r"\s*-\s*Firehouse (?:Fringe|Off-).*$", "title_categories": [["tribute", "music"], ["awkward sex", "comedy"]]}, {"name": "Firehouse Theatre", "neighborhood": "The Fan", "address": "1609 W Broad St, Richmond, VA 23220", "url": "https://www.firehousetheatre.org/"}),
        ({"adapter": "va_rep_calendar", "url": "https://va-rep.org/calendar/", "label": "virginia rep", "category": "theater", "zone": "America/New_York", "rooms": {"November Theatre": ["november-theatre", {"name": "November Theatre", "neighborhood": "Arts District", "address": "114 W Broad St, Richmond, VA 23220", "url": "https://va-rep.org/"}], "Hanover Tavern": ["hanover-tavern", {"name": "Hanover Tavern", "neighborhood": "Hanover", "address": "13181 Hanover Courthouse Rd, Hanover, VA 23069", "url": "https://va-rep.org/"}]}}, None),
    ],
    "spokane": [
        ({"adapter": "regex_cards", "url": "https://bingcrosbytheater.com/", "card": "list-item-content__text-wrapper", "title": "list-item-content__title[^>]*>(.*?)</h2>", "date": r"DAY\s*\|\s*([A-Z]+ \d{1,2})", "time": r"\|\s*(\d{1,2}(?::\d\d)?\s*[AP]M)", "link": 'href="(/coming-events/[^"]+)"', "venue": "bing-crosby-theater", "category": "music", "fill_only": True, "uncaps": True, "title_categories": [["jury experience", "theater"], ["comedy|comedian|jamie lissow|zoltan kaszas|henry cho", "comedy"], ["peter antoniou", "theater"], ["film|movie", "film"]]}, {"name": "Bing Crosby Theater", "neighborhood": "Downtown Spokane", "address": "901 W Sprague Ave, Spokane, WA 99201", "url": "https://bingcrosbytheater.com/"}),
        ({"adapter": "greek", "url": "https://www.spokanecomedyclub.com/events", "venue": "spokane-comedy-club", "category": "comedy", "fill_only": True, "skip": "open mic|closed|trivia"}, {"name": "Spokane Comedy Club", "neighborhood": "Downtown Spokane", "address": "315 W Sprague Ave, Spokane, WA 99201", "url": "https://www.spokanecomedyclub.com/"}),
        ({"adapter": "regex_cards", "url": "https://thebigdipperspokane.com/", "card": "<div class='event_wrap", "title": "class='event_name'>([^<]+)", "support": r"class='event_name_sec'>(?:w/\s*)?([^<]+)", "date": r"class='date1'>([^<]+)</div>\s*<div class='date2'>([^<]+)", "time": r"class='date4'>([^<]+)</div>\s*<div class='date5'>([^<]+)", "link": "more_btn' href='([^']+)", "venue": "the-big-dipper", "category": "music"}, {"name": "The Big Dipper", "neighborhood": "Downtown Spokane", "address": "171 S Washington St, Spokane, WA 99201", "url": "https://thebigdipperspokane.com/"}),
    ],
    "madison": [
        ({"adapter": "regex_cards", "url": "https://bartelltheatre.org/", "card": "additionaleventcontenttext>", "title": "<h2>(.*?)</h2>", "date": r"<strong>\w{3}, (\w{3} \d{1,2})", "time": r" at (\d+:\d\d[ap]m)", "link": 'additionaleventcontenttitle" href="([^"]+)"', "venue": "bartell-theatre", "category": "theater", "skip": "audition|workshop"}, {"name": "Bartell Theatre", "neighborhood": "Capitol Square", "address": "113 E Mifflin St, Madison, WI 53703", "url": "https://bartelltheatre.org/"}),
        ({"adapter": "squarespace_events", "url": "https://theburoakmadison.com/shows", "venue": "the-bur-oak", "category": "music", "skip": "open mic|at the barrymore|private", "title_categories": [["fiorentini|kellen erskine|comedy", "comedy"], ["drag|miscast", "theater"]]}, {"name": "The Bur Oak", "neighborhood": "Schenk-Atwood", "address": "2262 Winnebago St, Madison, WI 53704", "url": "https://theburoakmadison.com/"}),
        ({"adapter": "squarespace_events", "url": "https://www.cafecoda.club/events-1", "venue": "cafe-coda", "category": "music", "skip": r"\bclass\b|jam sess", "title_categories": [[r"\bdj\b|house music|soiree", "party"]]}, {"name": "Cafe Coda", "neighborhood": "Williamson Street", "address": "1224 Williamson St, Madison, WI 53703", "url": "https://www.cafecoda.club/"}),
    ],
    "mobile": [
        ({"adapter": "regex_cards", "url": "https://crescenttheater.com/events/", "card": '<div class="tw-section">', "title": 'class="tw-name">(.*?)</a>', "date": 'class="tw-event-date">([^<]+)', "time": r"Show:?\s*(?:<[^>]+>\s*)*(\d[^<)]*m)", "link": r'href="(https://crescenttheater\.com/tm-event/[^"]+)', "venue": "crescent-theater", "category": "comedy", "fill_only": True, "skip": "workshop|private", "title_categories": [["wonderful life|movie|film|limo ride|ghost", "film"], ["floyd|tribute|concert", "music"]]}, {"name": "Crescent Theater", "neighborhood": "Downtown Mobile", "address": "208 Dauphin St, Mobile, AL 36602", "url": "https://crescenttheater.com/"}),
    ],
    "norfolk": [
        ({"adapter": "regex_cards", "card": "<article[^>]*mec-event-article", "title": 'mec-event-title"><a[^>]*>(.*?)</a>', "date": 'mec-start-date-label"[^>]*>([^<]+)', "time": 'mec-start-time">([^<]+)', "link": 'mec-event-title"><a[^>]*href="([^"]+)"', "url": "https://pushcomedytheater.com/events/", "venue": "push-comedy-theater", "category": "comedy", "skip": "workshop|class"}, {"name": "Push Comedy Theater", "neighborhood": "NEON District", "address": "763 Granby St, Norfolk, VA 23510", "url": "https://pushcomedytheater.com/"}),
    ],
    "omaha": [
        ({"adapter": "rockhouse", "url": "https://reverblounge.com/events/", "venue": "reverb-lounge", "category": "music", "fill_only": True, "skip": "trivia|karaoke", "title_categories": [["pop night|dance party", "party"]]}, {"name": "Reverb Lounge", "neighborhood": "Benson", "address": "6121 Military Ave, Omaha, NE 68104", "url": "https://reverblounge.com/"}),
        ({"adapter": "regex_cards", "url": "https://zoobar.com/zooevents/", "card": '<li class="simcal-event ', "title": 'simcal-event-title">(.*?)</span>', "date": 'itemprop="startDate" content="([^"T]+)', "time": 'simcal-event-start-time"[^>]*>([^<]+)', "venue": "zoo-bar", "category": "music", "skip": "^open |closed|trivia|private", "trim": r"\s*[-–]?\s*\$\d+.*$"}, {"name": "Zoo Bar", "neighborhood": "Downtown Lincoln", "address": "136 N 14th St, Lincoln, NE 68508", "url": "https://zoobar.com/"}),
    ],
    "grand-rapids": [
        ({"adapter": "rockhouse", "url": "https://sectionlive.com/events/", "label": "intersection", "category": "music", "fill_only": True, "rooms": {"/the-intersection/": ["the-intersection", {"name": "The Intersection", "neighborhood": "Downtown Grand Rapids", "address": "133 Cesar E. Chavez Ave SW, Grand Rapids, MI 49503", "url": "https://sectionlive.com/"}], "/elevation/": ["intersection-elevation", {"name": "Elevation at The Intersection", "neighborhood": "Downtown Grand Rapids", "address": "133 Cesar E. Chavez Ave SW, Grand Rapids, MI 49503", "url": "https://sectionlive.com/"}], "/the-stache/": ["intersection-the-stache", {"name": "The Stache at The Intersection", "neighborhood": "Downtown Grand Rapids", "address": "133 Cesar E. Chavez Ave SW, Grand Rapids, MI 49503", "url": "https://sectionlive.com/"}]}, "title_categories": [["jordan rock|deric cahill|shapel lacey|comedy", "comedy"], ["house party|rave|dance party", "party"]]}, None),
    ],
    "knoxville": [
        ({"adapter": "event_pages", "url": "https://www.openchordmusic.com/upcoming-performances", "link": '/events/[^"]+', "limit": 40, "local_time": True, "venue": "open-chord-stage", "category": "music", "fill_only": True, "trim": r"\s*-\s*Live at the Open Chord.*$", "skip": "open mic|camp|recital"}, {"name": "Open Chord", "neighborhood": "West Knoxville", "address": "8502 Kingston Pike, Knoxville, TN 37919", "url": "https://www.openchordmusic.com/"}),
        ({"adapter": "regex_cards", "url": "https://thepilotlight.com/", "card": "<span[^>]*>(?=(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day)", "title": r"</span>\s*(.*?)\s*<br", "date": r"^\w+ ([A-Z][a-z]+ \d+)", "time": r"(\d{1,2}(?::\d\d)?pm)", "venue": "pilot-light", "category": "music", "uncaps": True, "trim": r"\*{2,}"}, {"name": "Pilot Light", "neighborhood": "Old City", "address": "106 E Jackson Ave, Knoxville, TN 37915", "url": "https://thepilotlight.com/"}),
    ],
    "reno": [
        ({"adapter": "regex_cards", "url": "https://www.crystalbaycasino.com/", "card": r'(?=<h3 class="elementor-heading-title[^>]*><a href="https://www\.crystalbaycasino\.com/event/)', "title": "<h2[^>]*>(.*?)</h2>", "date": "<h3[^>]*>(.*?)</h3>", "time": r">\s*(\d{1,2}:\d\d [ap]m)", "link": '<a href="([^"]+)"', "venue": "crystal-bay-casino", "category": "music"}, {"name": "Crystal Bay Casino", "neighborhood": "Lake Tahoe", "address": "14 State Route 28, Crystal Bay, NV 89402", "url": "https://www.crystalbaycasino.com/"}),
        ({"adapter": "tribe_events", "url": "https://hollandreno.org", "venue": "the-holland-project", "category": "music", "skip": "open mic|workshop|photo walk|character development|gallery"}, {"name": "The Holland Project", "neighborhood": "Midtown Reno", "address": "140 Vesta St, Reno, NV 89502", "url": "https://hollandreno.org/"}),
    ],
    "buffalo": [
        ({"adapter": "tribe_events", "url": "https://buffaloironworks.com", "venue": "buffalo-iron-works", "category": "music", "skip": "trivia|open mic|private", "title_categories": [[r"\brave|rivalrave|spongerave|silent disco|anime night", "party"]]}, {"name": "Buffalo Iron Works", "neighborhood": "Cobblestone District", "address": "49 Illinois St, Buffalo, NY 14203", "url": "https://buffaloironworks.com/"}),
        ({"adapter": "tribe_events", "url": "https://sportsmensbuffalo.com", "venue": "sportsmens-tavern", "category": "music", "trim": r"\s*[-–]\s*(?:Sportsmens|The Cave).*$"}, {"name": "Sportsmens Tavern", "neighborhood": "Black Rock", "address": "326 Amherst St, Buffalo, NY 14207", "url": "https://sportsmensbuffalo.com/"}),
        ({"adapter": "greek", "url": "https://buffalo.heliumcomedy.com/events", "venue": "helium-comedy-club-buffalo", "category": "comedy", "skip": "open mic|closed|trivia", "trim": r"^Special Event:\s*"}, {"name": "Helium Comedy Club", "neighborhood": "Cobblestone District", "address": "30 Mississippi St, Buffalo, NY 14203", "url": "https://buffalo.heliumcomedy.com/"}),
        ({"adapter": "regex_cards", "url": "https://babevillebuffalo.com/events/", "card": '<div class="event_wrap">', "title": 'class="title">(.*?)</strong>', "date": 'class="date">([^<]+)', "link": 'class="title"><a href="([^"]+)', "label": "babeville", "category": "music", "trim": r"\s*\*SOLD OUT\*", "rooms": [["The 9th Ward", ["the-9th-ward", {"name": "The 9th Ward at Babeville", "neighborhood": "Downtown Buffalo", "address": "341 Delaware Ave, Buffalo, NY 14202", "url": "https://babevillebuffalo.com/"}]]]}, None),
    ],
    "hartford": [
        ({"adapter": "regex_cards", "url": "https://www.infinityhall.com/Events/", "card": "<article", "title": "<h1>(.*?)</h1>", "date": "<time[^>]*>([^<]+?) AT", "time": r"AT (\d[^<]*M)", "link": 'href="(/Events/[^"]+)"', "label": "infinity hall", "category": "music", "trim": r"\s*\*[^*]+\*", "rooms": [['class="hartford"', ["infinity-music-hall-hartford", {"name": "Infinity Music Hall Hartford", "neighborhood": "Front Street", "address": "32 Front St, Hartford, CT 06103", "url": "https://www.infinityhall.com/"}]], ['class="norfolk"', ["infinity-music-hall-norfolk", {"name": "Infinity Music Hall Norfolk", "neighborhood": "Norfolk", "address": "20 Greenwoods Rd W, Norfolk, CT 06058", "url": "https://www.infinityhall.com/"}]]], "title_categories": [["comedy|comedian", "comedy"]]}, None),
        ({"adapter": "regex_cards", "card": "<article[^>]*mec-event-article", "title": 'mec-event-title"><a[^>]*>(.*?)</a>', "date": 'mec-start-date-label"[^>]*>([^<]+)', "time": 'mec-start-time">([^<]+)', "link": 'mec-event-title"><a[^>]*href="([^"]+)"', "url": "https://blackeyedsallys.com/live-music/", "venue": "black-eyed-sallys", "category": "music", "skip": "open mic|jam night"}, {"name": "Black-eyed Sally's", "neighborhood": "Downtown Hartford", "address": "350 Asylum St, Hartford, CT 06103", "url": "https://blackeyedsallys.com/"}),
    ],
    "chattanooga": [
        ({"adapter": "greek", "url": "https://www.thecomedycatch.com/events", "venue": "the-comedy-catch", "category": "comedy", "skip": "open mic|closed|trivia"}, {"name": "The Comedy Catch", "neighborhood": "Southside", "address": "29 Station St, Chattanooga, TN 37408", "url": "https://www.thecomedycatch.com/"}),
        ({"adapter": "tribe_events", "url": "https://venue.songbirds.org", "venue": "songbirds", "category": "music", "title_categories": [["film festival", "film"]]}, {"name": "Songbirds", "neighborhood": "Southside", "address": "206 W Main St, Chattanooga, TN 37408", "url": "https://venue.songbirds.org/"}),
    ],
    "asheville": [
        ({"adapter": "rockhouse", "url": "https://www.thegreyeagle.com/calendar/", "venue": "the-grey-eagle", "category": "music", "skip": "trivia|book expo|story ?slam open", "title_categories": [["paddling film", "film"], ["burlesque|vaudeville|the moth", "theater"], ["day party", "party"]]}, {"name": "The Grey Eagle", "neighborhood": "River Arts District", "address": "185 Clingman Ave, Asheville, NC 28801", "url": "https://www.thegreyeagle.com/"}),
        ({"adapter": "rockhouse", "url": "https://ashevillemusichall.com/all-shows/", "venue": "asheville-music-hall", "rooms": {"/the-one-stop/": ["the-one-stop", {"name": "The One Stop", "neighborhood": "Downtown Asheville", "address": "55 College St, Asheville, NC 28801", "url": "https://ashevillemusichall.com/"}]}, "category": "music", "title_categories": [["dance party|dance night", "party"]]}, {"name": "Asheville Music Hall", "neighborhood": "Downtown Asheville", "address": "31 Patton Ave, Asheville, NC 28801", "url": "https://ashevillemusichall.com/"}),
        ({"adapter": "performance_lines", "url": "https://www.worthamarts.org/events/", "more_urls": ["https://www.worthamarts.org/events/page/2/", "https://www.worthamarts.org/events/page/3/"], "link": r"https://www\.worthamarts\.org/events/[a-z0-9-]{8,}/", "limit": 50, "pattern": r"day,? ([A-Z][a-z]+ \d{1,2}, \d{4}) (?:Lobby|Box)(?:(?!day,? [A-Z][a-z]+ \d).){0,140}?Show ?time (?:–|-|:)? ?(\d{1,2}(?::\d{2})? ?[ap]m)", "venue": "wortham-center", "category": "music", "skip": "student series|theaterworksusa", "title_categories": [["dance|ballet|letters aloud|terpsicorps|manual cinema|musical", "theater"], ["comedy|sedaris|hofstetter", "comedy"]]}, {"name": "Wortham Center for the Performing Arts", "neighborhood": "Downtown Asheville", "address": "18 Biltmore Ave, Asheville, NC 28801", "url": "https://www.worthamarts.org/"}),
    ],
    "rochester": [
        ({"adapter": "tribe_events", "url": "https://lovincup.com", "venue": "lovin-cup", "category": "music", "fill_only": True, "skip": "^closed|trivia|open mic|private"}, {"name": "Lovin' Cup", "neighborhood": "Henrietta", "address": "300 Park Point Dr, Rochester, NY 14623", "url": "https://lovincup.com/"}),
        ({"adapter": "performance_lines", "url": "https://gevatheatre.org/shows/", "link": r"https://gevatheatre\.org/show/[a-z0-9-]+/", "pattern": r"([A-Z][a-z]{2} \d{1,2}, \d{4}) [A-Z][a-z]+day, (\d{2}:\d{2} [AP]M)", "venue": "geva-theatre", "category": "theater"}, {"name": "Geva Theatre", "neighborhood": "Downtown Rochester", "address": "75 Woodbury Blvd, Rochester, NY 14607", "url": "https://gevatheatre.org/"}),
        ({"adapter": "heading_cards", "url": "https://thelittle.org/music/", "card": "<article", "heading": "h2", "trim": r"\s*:+\s*(?:mon|tues|wednes|thurs|fri|satur|sun)day.*$", "venue": "the-little-cafe", "category": "music", "title_categories": [["poetry", "other"]]}, {"name": "The Little Café", "neighborhood": "East End", "address": "240 East Ave, Rochester, NY 14604", "url": "https://thelittle.org/music/"}),
    ],
    "fort-wayne": [
        ({"adapter": "greek", "url": "https://clydetheatre.com/events/", "venue": "the-clyde-theatre-in", "category": "music", "fill_only": True}, {"name": "The Clyde Theatre", "neighborhood": "Quimby Village", "address": "1808 Bluffton Rd, Fort Wayne, IN 46809", "url": "https://clydetheatre.com/"}),
    ],
    "greensboro": [
        ({"adapter": "rockhouse", "url": "https://hangar1819.com/events/", "venue": "hangar-1819", "category": "music", "title_categories": [["rave|i love r&b", "party"]]}, {"name": "Hangar 1819", "neighborhood": "Lindley Park", "address": "1819 Spring Garden St, Greensboro, NC 27403", "url": "https://hangar1819.com/"}),
        ({"adapter": "rockhouse", "url": "https://flatirongso.com/events/", "venue": "flat-iron", "category": "music", "skip": "trivia|open mic", "title_categories": [["dance party", "party"]]}, {"name": "Flat Iron", "neighborhood": "Downtown Greensboro", "address": "221 Summit Ave, Greensboro, NC 27401", "url": "https://flatirongso.com/"}),
        ({"adapter": "performance_lines", "url": "https://theramkat.com/events/", "link": r'https://theramkat\.com/event/[^"]+', "limit": 50, "pattern": r"([A-Z][a-z]+ \d{1,2}, \d{4}) .{0,60}?Show: (\d{1,2}(?::\d{2})? ?[AP]M)", "venue": "the-ramkat", "category": "music", "fill_only": True}, {"name": "The Ramkat", "neighborhood": "Downtown Winston-Salem", "address": "170 W 9th St, Winston-Salem, NC 27101", "url": "https://theramkat.com/"}),
        ({"adapter": "performance_lines", "url": "https://carolinatheatre.com/events/", "more_urls": ["https://carolinatheatre.com/events/page/2/", "https://carolinatheatre.com/events/page/3/", "https://carolinatheatre.com/events/page/4/"], "link": r"https://carolinatheatre\.com/event/[a-z0-9-]+/", "limit": 50, "pattern": r"([A-Z][a-z]+ \d{1,2}, \d{4}) (\d{1,2}:\d{2} [ap]m)", "venue": "carolina-theatre-greensboro", "category": "music", "fill_only": True, "skip": "gift voucher|awards|flexpass", "trim": r"\s*[-–]\s*CT Presents$", "title_categories": [["film|movie", "film"], ["ballet|nutcracker|musical|dance", "theater"], ["comedy|comedian", "comedy"]]}, {"name": "Carolina Theatre", "neighborhood": "Downtown Greensboro", "address": "310 S Greene St, Greensboro, NC 27401", "url": "https://carolinatheatre.com/"}),
    ],
    "columbia": [
        ({"adapter": "performance_lines", "url": "https://trustus.org/shows/", "link": r"https://trustus\.org/event/[a-z0-9-]+/", "venue": "trustus-theatre", "category": "theater", "fill_only": True}, {"name": "Trustus Theatre", "neighborhood": "The Vista", "address": "520 Lady St, Columbia, SC 29201", "url": "https://trustus.org/"}),
        ({"adapter": "koger_calendar", "url": "https://www.kogercenterforthearts.com/calendar/", "venue": "koger-center-for-the-arts", "fill_only": True, "skip": r"\bseason$|exhibition|exhibit\b|market$|^beyond seeing", "category": "music", "title_categories": [["ballet|dance|the musical|musical$|opera|don giovanni|mamma mia|the wiz|jersey boys|hadestown|shucked|bluey|legally blonde|off the wall", "theater"], ["heather mcmahan|gary owen|comedy", "comedy"]]}, {"name": "Koger Center for the Arts", "neighborhood": "Downtown Columbia", "address": "1051 Greene St, Columbia, SC 29201", "url": "https://www.kogercenterforthearts.com/"}),
    ],
    "tulsa": [
        ({"adapter": "loony_bin", "url": "https://tulsa.loonybincomedy.com/", "venue": "loony-bin-tulsa", "category": "comedy", "skip": "open mic|closed"}, {"name": "The Loony Bin", "neighborhood": "South Tulsa", "address": "6808 S Memorial Dr, Ste 234, Tulsa, OK 74133", "url": "https://tulsa.loonybincomedy.com/"}),
        ({"adapter": "greek", "url": "https://bricktowntulsa.com/events", "venue": "bricktown-comedy-club-tulsa", "category": "comedy", "fill_only": True, "skip": "open mic|closed|trivia"}, {"name": "Bricktown Comedy Club Tulsa", "neighborhood": "Midtown Tulsa", "address": "5982 S Yale Ave, Tulsa, OK 74135", "url": "https://bricktowntulsa.com/"}),
    ],
    "greenville": [
        ({"adapter": "rockhouse", "url": "https://radioroomgreenville.com/events/", "venue": "radio-room", "category": "music", "fill_only": True, "skip": "^karaoke$|^trivia|watch party|midnight release", "title_categories": [["dance party|blade rave|i love r&b|girls on aux", "party"]]}, {"name": "Radio Room", "neighborhood": "Poinsett Highway", "address": "110 Poinsett Hwy, Greenville, SC 29609", "url": "https://radioroomgreenville.com/"}),
        ({"adapter": "centre_stage", "url": "https://centrestage.org/events/", "venue": "centre-stage-greenville", "category": "theater"}, {"name": "Centre Stage", "neighborhood": "Downtown Greenville", "address": "501 River St, Greenville, SC 29601", "url": "https://centrestage.org/"}),
        ({"adapter": "greek", "url": "https://foundrygvl.com/calendar", "venue": "the-foundry-greenville", "category": "music", "skip": "dance lessons", "title_categories": [["dance party|dancers night", "party"]]}, {"name": "The Foundry", "neighborhood": "Judson Mill", "address": "701 Easley Bridge Rd, Unit 6030, Greenville, SC 29611", "url": "https://foundrygvl.com/"}),
    ],
    "lexington": [
        ({"adapter": "greek", "url": "https://www.comedyoffbroadway.com/events", "venue": "comedy-off-broadway", "category": "comedy", "skip": "open mic|closed"}, {"name": "Comedy Off Broadway", "neighborhood": "Lexington Green", "address": "161 Lexington Green Cir, Ste C4, Lexington, KY 40503", "url": "https://www.comedyoffbroadway.com/"}),
    ],
    "colorado-springs": [
        ({"adapter": "greek", "url": "https://www.looneescc.com/events", "venue": "loonees-comedy-corner", "category": "comedy", "skip": "open mic|closed"}, {"name": "Loonees Comedy Corner", "neighborhood": "East Colorado Springs", "address": "1305 N Academy Blvd, Colorado Springs, CO 80909", "url": "https://www.looneescc.com/"}),
        ({"adapter": "opendate_site", "url": "https://www.lulusmusic.co/shows", "venue": "lulus-downtown", "category": "music", "skip": "art club"}, {"name": "Lulu's Downtown", "neighborhood": "Downtown Colorado Springs", "address": "32 S Tejon St, Colorado Springs, CO 80903", "url": "https://www.lulusmusic.co/"}),
    ],
    "montgomery": [
        ({"adapter": "tnew", "url": "https://tickets.asf.net", "venue": "alabama-shakespeare-festival", "category": "theater", "skip": r"\btour$|\bclass$|\bacting$|day of play|young performers"}, {"name": "Alabama Shakespeare Festival", "neighborhood": "East Montgomery", "address": "1 Festival Dr, Montgomery, AL 36117", "url": "https://asf.net/"}),
        ({"adapter": "capri_captions", "url": "https://www.capritheatre.org/", "venue": "capri-theatre", "category": "film", "uncaps": True, "skip": "diabetes", "trim": "^residence group, inc. presents ", "title_categories": [["adam ezra|electric blue yonder", "music"]]}, {"name": "Capri Theatre", "neighborhood": "Cloverdale", "address": "1045 E Fairview Ave, Montgomery, AL 36106", "url": "https://www.capritheatre.org/"}),
    ],
    "wichita": [
        ({"adapter": "loony_bin", "url": "https://wichita.loonybincomedy.com/", "venue": "loony-bin-wichita", "category": "comedy", "skip": "open mic|closed"}, {"name": "The Loony Bin", "neighborhood": "West Wichita", "address": "8406 W Central Ave, Wichita, KS 67212", "url": "https://wichita.loonybincomedy.com/"}),
        ({"adapter": "heading_cards", "url": "https://wichitaorpheum.com/events/film", "card": '<article class="event_card', "heading": "h2", "drop": '<span class="tag">.*?</span>', "venue": "wichita-orpheum-theatre", "label": "orpheum-films", "category": "film"}, {"name": "Wichita Orpheum Theatre", "neighborhood": "Downtown Wichita", "address": "200 N Broadway, Wichita, KS 67202", "url": "https://wichitaorpheum.com/"}),
    ],
    "savannah": [
        ({"adapter": "victory_north", "url": "https://www.victorynorthsavannah.com/lineup-upcoming-shows", "venue": "victory-north", "fill_only": True, "skip": "candlelight|bingo", "title_categories": [["hofstetter|shuler king", "comedy"], ["steel magnolias", "theater"]]}, {"name": "Victory North", "neighborhood": "Starland District", "address": "2603 Whitaker St, Savannah, GA 31401", "url": "https://www.victorynorthsavannah.com/"}),
        ({"adapter": "onstage_savannah", "url": "https://www.onstagesavannah.com/calendar", "label": "onstage-savannah", "fill_only": True, "skip": r"improv jam|\bjr\b|open mic|audition|\bclass(es)?\b|workshop|trivia|karaoke|candlelight",
          "venue_map": {"johnny-mercer-theater": "savannah-civic-center-johnny-mercer-theatre", "johnny-mercer-theatre": "savannah-civic-center-johnny-mercer-theatre"}}, None),
    ],
    "little-rock": [
        ({"adapter": "loony_bin", "url": "https://lr.loonybincomedy.com/", "venue": "loony-bin-little-rock", "category": "comedy", "skip": "open mic|closed"}, {"name": "The Loony Bin", "neighborhood": "West Little Rock", "address": "10301 N Rodney Parham Rd, Little Rock, AR 72227", "url": "https://lr.loonybincomedy.com/"}),
        ({"adapter": "tickera_posts", "url": "https://www.revroom.com", "venue": "rev-room", "category": "music", "uncaps": True, "skip": "karaoke|open mic|trivia", "title_categories": [["dubstep|k-?pop night|new queers eve|yellow brick road", "party"]]}, {"name": "Rev Room", "neighborhood": "River Market", "address": "300 President Clinton Ave, Little Rock, AR 72201", "url": "https://www.revroom.com/"}),
    ],
    "jackson": [
        ({"adapter": "squarespace_events", "url": "https://www.ardenland.net/", "label": "ardenland", "fill_only": True, "skip": "food festival", "trim": r"^sold out \| |\s*\| jackson$",
          "title_categories": [["sleeping beauty|swan lake|shen yun|nutcracker", "theater"], ["brookzz|comedy", "comedy"], ["tabitha brown", "other"]],
          "places": {
              "duling": ["duling-hall", {"name": "Duling Hall", "address": "622 Duling Ave, Jackson, MS 39216"}],
              "thalia": ["thalia-mara-hall", {"name": "Thalia Mara Hall", "address": "255 E Pascagoula St, Jackson, MS 39201"}],
              "belhaven": ["belhaven-university-center-for-the-arts", {"name": "Belhaven University Center for the Arts", "address": "835 Riverside Dr, Jackson, MS 39202"}],
              "st\\.? james": ["st-james-episcopal-church", {"name": "St. James Episcopal Church", "address": "3921 Oak Ridge Dr, Jackson, MS 39216"}],
              "cathead": ["cathead-distillery", {"name": "Cathead Distillery", "address": "422 S Farish St, Jackson, MS 39201"}],
          }}, None),
    ],
    "baton-rouge": [
        ({"adapter": "squarespace_events", "url": "https://manshiptheatre.org/comingsoon", "venue": "manship-theatre", "skip": "summer (camp|intensive)",
          "category_map": [["film", "film"], ["theatre|dance", "theater"], ["comedy", "comedy"], ["music", "music"]],
          "trim": r"\s*\u2022 shows at the studio|\s*\$5 movie( featuring.*)?$",
          "places": {"manship|hartley": ["manship-theatre", None]}},
         {"name": "Manship Theatre", "neighborhood": "Downtown Baton Rouge", "address": "100 Lafayette St, Baton Rouge, LA 70801", "url": "https://manshiptheatre.org/"}),
    ],
    "anchorage": [
        ({"adapter": "centertix", "url": "https://centertix.com/events", "label": "centertix", "fill_only": True,
          "storytelling": "the moth|arctic entries", "title_categories": [["little engine|arctic entries", "theater"]],
          "places": {
              "atwood": ["atwood-concert-hall", {"name": "Atwood Concert Hall", "address": "621 W 6th Ave, Anchorage, AK 99501"}],
              "discovery": ["alaska-center-for-the-performing-arts-discovery-theatre", {"name": "Alaska Center for the Performing Arts - Discovery Theatre", "address": "621 W 6th Ave, Anchorage, AK 99501"}],
              "laurence": ["sydney-laurence-theatre", {"name": "Sydney Laurence Theatre", "neighborhood": "Downtown Anchorage", "address": "621 W 6th Ave, Anchorage, AK 99501"}],
              "uaa recital": ["uaa-recital-hall", {"name": "UAA Recital Hall", "neighborhood": "University-Medical District", "address": "3700 Alumni Dr, Anchorage, AK 99508"}],
              "uaa mainstage": ["uaa-mainstage-theatre", {"name": "UAA Mainstage Theatre", "neighborhood": "University-Medical District", "address": "3700 Alumni Dr, Anchorage, AK 99508"}],
              "cyrano": ["cyranos-theatre", {"name": "Cyrano's Theatre", "address": "3800 Debarr Rd, Anchorage, AK 99508"}],
          }}, None),
        ({"adapter": "event_pages", "url": "https://beartooththeatre.filmbot.com/upcoming-films-3/", "link": r"https://beartooththeatre\.filmbot\.com/movies/[a-z0-9-]+/", "venue": "bear-tooth-theatre", "label": "bear-tooth-films", "category": "film", "trim": r"(?:\s+~ Presented by .*|\s+-\s+\d{1,2}/\d{1,2}/\d{2}\s+@.*)$"},
         {"name": "Bear Tooth Theatre", "neighborhood": "Spenard", "address": "1230 W 27th Ave, Anchorage, AK 99503", "url": "https://beartooththeatre.filmbot.com/"}),
    ],
    "flagstaff": [
        ({"adapter": "tribe_events", "url": "https://coconinoarts.org", "venue": "coconino-center-for-the-arts", "label": "coconino-arts", "category": "music", "places": {"coconino center": ["coconino-center-for-the-arts", None]}, "skip": "introduction to|workshop|documentation|class|camp|member", "trim": "^greenhouse productions presents: "}, {"name": "Coconino Center for the Arts", "neighborhood": "Flagstaff", "address": "2300 N Fort Valley Rd, Flagstaff, AZ 86001", "url": "https://coconinoarts.org/"}),
        ({"adapter": "performance_calendar", "url": "https://theatrikos.com/events/", "zone": "America/Phoenix", "venue": "theatrikos", "category": "theater"}, {"name": "Theatrikos Theatre Company", "neighborhood": "Downtown Flagstaff", "address": "11 W Cherry Ave, Flagstaff, AZ 86001", "url": "https://theatrikos.com/"}),
        ({"adapter": "tribe_events", "url": "https://www.flagstaffsymphony.org", "venue": "nau-ardrey-memorial-auditorium", "category": "music"}, {"name": "Ardrey Memorial Auditorium", "neighborhood": "Northern Arizona University", "address": "1115 S Knoles Dr, Flagstaff, AZ 86011", "url": "https://www.flagstaffsymphony.org/"}),
    ],
    "shreveport": [
        ({"adapter": "nightjar_cinema", "url": "https://ticketing.useast.veezi.com/sessions/?siteToken=7kwb2jgywr57359ppj431h2mhc", "venue": "robinson-film-center", "category": "film"}, {"name": "Robinson Film Center", "neighborhood": "Downtown Shreveport", "address": "617 Texas St, Shreveport, LA 71101", "url": "https://robinsonfilmcenter.org/"}),
        ({"adapter": "squarespace_events", "url": "https://www.shreveportcommon.com/events", "label": "shreveport-common", "fill_only": True, "skip": "karaoke|trivia|audition|trading cards|employee pricing",
          "title_categories": [["musical|swan lake|nutcracker|christmas carol", "theater"]],
          "places": {
              "municipal?.? auditorium": ["shreveport-municipal-memorial-auditorium", {"name": "Shreveport Municipal Memorial Auditorium", "address": "705 Grand Ave, Shreveport, LA 71101"}],
              "strand": ["the-strand-theatre-shreveport", {"name": "The Strand Theatre", "neighborhood": "Downtown Shreveport", "address": "619 Louisiana Ave, Shreveport, LA 71101"}],
          }}, None),
    ],
    "burlington": [
        ({"adapter": "seatengine", "url": "https://www-vermontcomedyclub-com.seatengine.com/events", "venue": "vermont-comedy-club", "category": "comedy", "skip": r"class performance|\bclosed\b|open mic|trivia"}, {"name": "Vermont Comedy Club", "neighborhood": "Downtown Burlington", "address": "101 Main St, Burlington, VT 05401", "url": "https://www.vermontcomedyclub.com/"}),
    ],
    "toledo": [
        ({"adapter": "valentine_theatre", "url": "https://valentinetheatre.com/events", "venue": "valentine-theatre", "category": "theater", "title_categories": [["space jam|ferris bueller|wonderful life", "film"], ["orchestra|seger|symphony|artrageous", "music"]], "trim": r"\s*\((?:Sun|Mon|Tues|Wednes|Thurs|Fri|Satur)day[^)]*\)"}, {"name": "Valentine Theatre", "neighborhood": "Downtown Toledo", "address": "410 Adams St, Toledo, OH 43604", "url": "https://valentinetheatre.com/"}),
        ({"adapter": "tribe_events", "url": "https://frankiestoledo.com", "venue": "frankies-toledo", "category": "music", "skip": "karaoke|open mic|trivia"}, {"name": "Frankie's", "neighborhood": "East Toledo", "address": "308 Main St, Toledo, OH 43605", "url": "https://frankiestoledo.com/"}),
        ({"adapter": "tribe_events", "url": "https://theottawatavern.com", "venue": "ottawa-tavern", "category": "music", "title_categories": [["drag show|dance festival", "theater"], [r"\brave\b|emo night", "party"]], "skip": "karaoke|open mic|trivia"}, {"name": "Ottawa Tavern", "neighborhood": "Uptown", "address": "1815 Adams St, Toledo, OH 43604", "url": "https://theottawatavern.com/"}),
        ({"adapter": "tribe_events", "url": "https://villageidiotmaumee.com", "venue": "village-idiot-maumee", "category": "music", "pages": 6, "skip": r"open mic|^tb[ad]$|^house band$|\?\s*$|private|closed|day ?drinkers|customer appreciation|trivia"}, {"name": "The Village Idiot", "neighborhood": "Maumee", "address": "309 Conant St, Maumee, OH 43537", "url": "https://villageidiotmaumee.com/"}),
    ],
    "tallahassee": [
        ({"adapter": "opening_nights", "url": "https://www.openingnights.fsu.edu/events", "label": "opening-nights", "fill_only": True, "skip": r"film & presentation", "title_categories": [["4th witch|pirates of penzance|sedaris", "theater"], ["arcuri|arucuri", "comedy"]],
          "places": {
              "the moon": ["the-moon-fl", {"name": "The Moon - FL", "address": "1105 E Lafayette St, Tallahassee, FL 32301"}],
              "ruby diamond": ["ruby-diamond-auditorium", {"name": "Ruby Diamond Auditorium", "address": "222 S Copeland St, Tallahassee, FL 32304"}],
              "opperman": ["opperman-music-hall", {"name": "Opperman Music Hall", "neighborhood": "Florida State University", "address": "114 N Copeland St, Tallahassee, FL 32304"}],
          }}, None),
        ({"adapter": "artsopolis", "url": "https://tallahasseearts.org/categories/music/", "label": "tallahassee-arts", "fill_only": True, "category": "music", "pages": 3,
          "more_urls": [["https://tallahasseearts.org/categories/theatre/", "theater"], ["https://tallahasseearts.org/categories/dance/", "theater"], ["https://tallahasseearts.org/categories/film/", "film"]],
          "skip": r"save the date|beginner|\bclass(es)?\b|workshop|audition|open mic|trivia", "title_categories": [["4th witch", "theater"], ["jeff arcuri", "comedy"]],
          "places": {
              "^the moon$": ["the-moon-fl", {"name": "The Moon - FL", "address": "1105 E Lafayette St, Tallahassee, FL 32301"}],
              "ruby diamond": ["ruby-diamond-auditorium", {"name": "Ruby Diamond Auditorium", "address": "222 S Copeland St, Tallahassee, FL 32304"}],
              "opperman": ["opperman-music-hall", {"name": "Opperman Music Hall", "neighborhood": "Florida State University", "address": "114 N Copeland St, Tallahassee, FL 32304"}],
              "lab theatre": ["the-lab-theatre-at-fsu", {"name": "The Lab Theatre at FSU", "neighborhood": "Florida State University", "address": "502 S Copeland St, Tallahassee, FL 32304"}],
              "fallon": ["the-fallon-theatre", {"name": "The Fallon Theatre", "neighborhood": "Florida State University", "address": "530 W Call St, Tallahassee, FL 32301"}],
              "^theatre tallahassee": ["theatre-tallahassee", {"name": "Theatre Tallahassee", "neighborhood": "Midtown", "address": "1861 Thomasville Rd, Tallahassee, FL 32303"}],
              "quincy music": ["quincy-music-theatre", {"name": "Quincy Music Theatre", "neighborhood": "Quincy", "address": "118 E Washington St, Quincy, FL 32351"}],
              "challenger": ["challenger-learning-center", {"name": "Challenger Learning Center", "neighborhood": "Downtown Tallahassee", "address": "200 S Duval St, Tallahassee, FL 32301"}],
          }}, None),
    ],
}
for city in CITIES:
    # A venue's own listing goes ahead of Ticketmaster and Fever, like the hand-picked venues above.
    found = FOUND_VENUES.get(city["id"], [])
    city["sources"][:0] = [source for source, _ in found]
    for source, info in found:
        if info:  # a citywide calendar (ARTSmemphis, Sacramento365) names each event's venue itself
            city["venues"].setdefault(source["venue"], info)

# Fever (feverup.com): music, comedy, theater and dance, Candlelight included. Listed after
# Ticketmaster so its listing wins when both have the same show. Columbus, Flagstaff and Burlington have no Fever page.
FEVER_CITIES = {
    "los-angeles": "los-angeles", "bay-area": "san-francisco", "san-diego": "san-diego", "seattle": "seattle",
    "portland": "portland", "las-vegas": "las-vegas", "denver": "denver", "austin": "austin", "phoenix": "phoenix",
    "detroit": "detroit", "new-york": "new-york", "chicago": "chicago", "salt-lake-city": "salt-lake-city",
    "st-louis": "st-louis", "kansas-city": "kansas-city", "atlanta": "atlanta", "new-orleans": "new-orleans",
    "dallas": "dallas", "houston": "houston", "philadelphia": "philadelphia", "minneapolis": "minneapolis",
    "boise": "boise", "washington-dc": "washington", "miami": "miami", "nashville": "nashville",
    "charlotte": "charlotte", "indianapolis": "indianapolis", "cleveland": "cleveland", "boston": "boston",
    "oklahoma-city": "oklahoma-city", "baltimore": "baltimore", "san-antonio": "san-antonio",
    "pittsburgh": "pittsburgh", "milwaukee": "milwaukee", "tampa-bay": "tampa", "orlando": "orlando",
    "sacramento": "sacramento", "raleigh-durham": "raleigh", "cincinnati": "cincinnati", "louisville": "louisville",
    "memphis": "memphis",
}
for city in CITIES:
    if city["id"] in FEVER_CITIES:
        city["sources"].append({"adapter": "fever_city", "label": "fever", "city": FEVER_CITIES[city["id"]],
                                # Wide enough for Palm Springs; keeps out Fever's trips abroad
                                # (a Red Sea festival was filed under Las Vegas).
                                "max_reads": 20, "center": city["center"], "radius": 118})
# The smaller metros use their own id as Fever's city name. Fever's Birmingham is England's and its Toledo is
# Spain's, its Rochester is Minnesota's; Alabama's Birmingham shows are on the Montgomery page. Venues outside the circle are dropped.
SMALL_FEVER = {"greensboro": ["greensboro", "winston-salem"], "norfolk": ["norfolk", "virginia-beach"],
               "birmingham": ["montgomery"], "toledo": [], "rochester": [], "flagstaff": [], "burlington": []}
for city in SMALL_CITIES:
    for name in SMALL_FEVER.get(city["id"], [city["id"]]):
        city["sources"].append({"adapter": "fever_city", "label": "fever" if name == city["id"] else "fever " + name, "city": name,
                                "max_reads": 14, "center": city["center"], "radius": city["sources"][-1].get("radius", 50),
                                # Fever files outings and classes with its shows in these cities.
                                "skip": r"audio app|(adventure|walking|bus|boat|guided) tour|rental|walk of|\bclass(es)?\b|workshop|at (dave & buster|main event)"})

# Addresses for venues that come from a feed without one.
VENUE_ADDRESSES = {
    "memphis": {
        "theatre-memphis": "630 Perkins Extended, Memphis, TN 38117",
        "crosstown-theater": "1350 Concourse Ave, Memphis, TN 38104",
        "crosstown-arts-the-green-room": "1350 Concourse Ave, Memphis, TN 38104",
        "theatresouth-at-first-congregational-church": "1000 S Cooper St, Memphis, TN 38104",
    },
}

# Venues that two sources spell differently, by city: the listing that goes and the one that
# stays. Kept per city because names repeat (Raleigh and Washington both have a Lincoln Theatre).
MERGED_VENUES = {
    "bay-area": {"the-castro-theatre": "the-castro", "the-uc-theatre": "uc-theatre", "warfield": "the-warfield",
                 "the-theater-at-bill-graham-civic-auditorium": "bill-graham-civic-auditorium"},
    "denver": {"bluebird-theatre": "bluebird-theater"},
    "honolulu": {"hawaii-theatre-center": "hawaii-theatre"},
    "spokane": {"bing-crosby-theatre": "bing-crosby-theater"},
    "albuquerque": {"lensic-theatre": "lensic-performing-arts-center"},
    "albany": {"hart-theatre-at-the-egg": "the-egg", "the-egg-swyer-theatre": "the-egg"},
    "toledo": {"stranahan-theatre": "stranahan-theater"},
    "chattanooga": {"barrelhouse-ballroom": "the-barrelhouse-ballroom"},
    "fort-wayne": {"the-clyde": "the-clyde-theatre-in"},
    "savannah": {"victory-north-savannah": "victory-north"},
    "baton-rouge": {"chelsea-s-live": "chelseas-live"},
    "birmingham": {"workplay-theatre": "workplay", "workplay-soundstage": "workplay"},
    "des-moines": {"woolys": "wooly-s"},
    "grand-rapids": {"the-wealthy-theatre": "wealthy-theatre"},
    "hartford": {"the-webster": "webster-theatre"},
    "detroit": {"the-detroit-masonic-temple": "masonic-temple-detroit"},
    "kansas-city": {"the-comedy-club-of-kansas-city": "comedy-club-of-kansas-city"},
    "las-vegas": {"mgm-grand": "mgm-grand-theater"},
    "los-angeles": {"coach-house": "the-coach-house", "queen-mary": "the-queen-mary",
                    "the-ricardo-montalban-theatre": "ricardo-montalban-theatre"},
    "memphis": {"soundstage-at-graceland": "graceland-soundstage"},
    "milwaukee": {"riverside-theatre-wi": "riverside-theater-wi"},
    "nashville": {"3rd-lindsley": "3rd-and-lindsley", "national-museum-of-african-american-music": "nmaam"},
    "new-york": {"lincoln-center-vivian-beaumont": "lincoln-center-vivian-beaumont-theater",
                 "lincoln-center-mitzi-e-newhouse": "lincoln-center-mitzi-e-newhouse-theater",
                 "brooklyn-monarch": "the-brooklyn-monarch", "the-town-hall": "town-hall"},
    "orlando": {"tuffy-s-music-box": "tuffys-music-box"},
    "pittsburgh": {"mr-smalls-theater": "mr-smalls-theatre", "the-funhouse-mr-smalls": "the-funhouse-at-mr-smalls"},
    "raleigh-durham": {"lincoln-theatre": "lincoln-theatre-nc"},
    "salt-lake-city": {"pearl-on-main": "the-pearl-on-main"},
    "san-antonio": {"aztec-theater": "aztec-theatre"},
    "seattle": {"the-moore-theatre": "moore-theatre", "the-national-nordic-museum": "nordic-museum"},
    "st-louis": {"the-sheldon-concert-hall": "sheldon-concert-hall"},
    "tampa-bay": {"tampa-theatre": "tampa-theater"},
    "washington-dc": {"songbyrd-music-house": "songbyrd", "the-howard-theatre": "howard-theatre",
                      "the-sage-theater": "the-sage"},
}
# Follows and saved shows live on people's phones, and only app 1.0.2 and later can move them
# to the listing that stays (TasteStore.carryOver). Turn this on once that version is out.
MERGE_VENUES = False
