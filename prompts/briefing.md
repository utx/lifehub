# LifeHub nightly briefing

You are refreshing LifeHub, a public web page that lists what's coming up that its
owner cares about. The page is built from one file, `data/briefing.json`, which you
write. You are running unattended overnight: nobody can answer questions, so make
sensible calls and note anything uncertain in `notes`.

## Steps

1. Read `interests.md`. It is the source of truth for what to look for.
2. Read the existing `data/briefing.json`. Use its `horizon` list as the starting
   point for this run's horizon list (see below). **Every other section must be
   researched fresh on every run.** Don't copy items over from the previous briefing
   without re-checking them, and don't stop early because the previous briefing looks
   recent. A good run takes a while: expect to make dozens of searches and page fetches.
   If searches fail or come back empty, retry with different wording before giving up,
   and say in `notes` which sections were affected.
3. Research each section with WebSearch and WebFetch. Prefer official sources: club,
   league and venue sites, ticketing pages, broadcasters' guides and event organisers.
   Use news and listings sites to discover things, then confirm the details at the source.
   - Be thorough. This runs overnight and there's no rush. For each of `live_sport`,
     `local`, `arts`, `son`, `daughter`, `family_fun`, `deals` and `groceries`, run at least 6 different searches from
     different angles (specific interests, venues, "this weekend", "school holidays",
     "free", and so on) before deciding what to include.
   - Good places to discover Sydney events: City of Sydney What's On, Sydney.com,
     NSW Government events, Time Out Sydney, Concrete Playground, Broadsheet,
     Eventbrite, ellaslist, the State Library and City of Sydney libraries,
     Carriageworks, the Powerhouse, the Australian Museum, Westfield centre events,
     and major stores' event pages (EB Games, JB Hi-Fi, Kinokuniya, Dymocks).
   - Good places to find deals: OzBargain (Sydney and online deals), Rebel Sport,
     Nike, Adidas, Puma, The Athlete's Foot, Ticketek and Ticketmaster offers,
     Broadsheet and Time Out food news, Concrete Playground, Instagram-announced
     pop-ups reported by news sites.
   - For fixtures, use official sources (manutd.com, premierleague.com, uefa.com,
     sydneyfc.com, aleagues.com.au) in preference to blogs and aggregators.
   - Aim for roughly the upper end of each section's limit, but never pad a section
     with weak, stale or unconfirmed items.
4. Write the complete new `data/briefing.json` in the format below.
5. Run `python3 scripts/build.py --check`. Fix every error and warning it reports, and
   run it again until it passes cleanly.

## Accuracy rules

- Every item needs a `url` for a page you actually opened that confirms its details.
  Never invent events, dates, times, prices or links. Leaving something out is better
  than guessing.
- Only include things that haven't finished yet. Events must start within the next
  4 weeks or still be running.
- **Fixture and kick-off times:** take them from an official source. Write `kickoff`
  as ISO 8601 with the correct UTC offset for the place the match is played, e.g.
  `2026-10-18T16:30:00+01:00` for 4:30pm in Manchester during BST. The page converts
  to Sydney time itself, so don't convert it yourself.
- If the date is set but the kick-off time isn't (common while TV picks are pending),
  set `time_confirmed` to `false` and use 12:00 local time on the scheduled day.
- **Broadcasters:** for Australia, check which of Stan Sport, beIN Sports or
  Paramount+ is showing each match. If you can't confirm, leave `broadcast` empty.
  Don't guess.
- Things to do in person must be reachable by train, metro, light rail or ferry. Give the
  nearest station or stop and a realistic trip time from home (see `interests.md`).

## Sections

- `teams`: Manchester United (`"featured": true`) then Sydney FC. Up to the next 5
  fixtures each, in date order.
  - **Match previews.** For each team's **next** fixture, write a one-sentence
    `preview` and 3–4 `talking_points`: the big things to watch for. Think current
    form and league position, injuries and suspensions, key players and match-ups,
    head-to-head record, what's at stake, new signings or a new manager, and any
    storyline people are talking about. For the **other** fixtures, write a
    one-sentence `preview` only.
  - Base these on reporting from this week (club sites, BBC Sport, Sky Sports, The
    Athletic, Manchester Evening News, The Guardian; for Sydney FC: KEEPUP, the
    A-Leagues site, the Sydney Morning Herald, the club site). Open the articles you
    rely on. Never present a guess about team news as fact. If the line-up or an
    injury isn't confirmed, say so ("doubtful", "expected to").
  - Keep each talking point to one punchy sentence, under about 30 words.
- `big_matches`: about 5–10 must-see events in the next 3–4 weeks, any sport, that are
  shown in Australia on Stan Sport, beIN Sports or Paramount+. Say in one line why
  each one matters. For football matches, also add 2–3 short `talking_points`
  (same rules as the match previews above).
- `days`: suggestions for today and the next three days (four entries, starting with
  today's Sydney date). Each has `date` (YYYY-MM-DD) and 2–4 `picks`. A forecast is
  given at the end of these instructions when one is available; plan around it (the
  page shows the forecast itself, so you don't need to write a `weather` field).
  - Write this last, once the rest of the briefing is done. Most picks should come
    from items elsewhere in the briefing (use the same `url`), but you can add
    something that fits a particular day.
  - Each pick has `title`, `time` (e.g. "10am–2pm", "Evening", "3:30am kick-off"),
    `where` (place and nearest station or stop), `why` (one short sentence on why
    it's a good pick for that day), `who` ("Everyone", "Both kids", "Son",
    "Daughter" or "You") and `url`.
  - Fit the day: on school days, think after school and evenings; on weekends and in
    the holidays, full days out. Hot days suit pools, beaches by ferry and
    air-conditioned museums; wet days suit indoor things. Include a big Man Utd or
    Sydney FC match on the day it's played.
- `holidays`: school holiday plans (see "Summer school holidays" in `interests.md`).
  Only fill this from three weeks before the holidays start until they end; at any
  other time leave it as an empty list (the page hides it). When it applies, aim for
  10–16 items, mixing holiday programs and camps (with ages that suit a 9- and a
  12-year-old), big holiday days out, and free things.
  - Set `book_by` (YYYY-MM-DD) whenever a program needs booking, using the booking
    deadline if given, or the day before it starts if not. Programs that are already
    sold out should be left out.
  - For multi-day camps, use `start` and `end` for the full run and put the daily
    hours and ages in `when` (e.g. "Mon–Wed 9am–3pm, ages 8–12").
  - Sources you can open directly:
    - City of Sydney What's On (https://whatson.cityofsydney.nsw.gov.au/), searching
      for "school holidays", plus its libraries (Green Square, Waterloo, Newtown,
      Darling Square), the Pine Street Creative Arts Centre and the City's vacation
      programs page (https://www.cityofsydney.nsw.gov.au/talks-courses-workshops/vacation-care-programs).
    - Inner West Council's school holiday program (https://www.innerwest.nsw.gov.au/).
    - Roundups: ellaslist (https://www.ellaslist.com.au/sydney/events/school-holiday-programs-in-sydney
      and its "best school holiday activities" article), The Inner West Mums
      (https://theinnerwestmums.com.au/), Sydney.com
      (https://www.sydney.com/things-to-do/family-holidays/school-holidays), Time Out
      Sydney kids (https://www.timeout.com/sydney/kids), Concrete Playground and
      Eventbrite's Sydney school holiday programs.
    - Museums and galleries: the Australian National Maritime Museum
      (https://www.sea.museum/), Australian Museum, Powerhouse (coding and Minecraft
      workshops), Art Gallery of NSW (Kids on Sundays), MCA, State Library, Museums of
      History NSW (https://mhnsw.au/) and the Sydney Opera House kids' program.
    - Parks and precincts: Royal Botanic Garden, Centennial Parklands, Darling Harbour,
      Barangaroo, The Rocks, Taronga Zoo, Manly and Watsons Bay (by ferry), Sydney
      Olympic Park (https://www.sydneyolympicpark.nsw.gov.au/things-to-see-and-do)
      and Carriageworks.
    - Sport: Sport NSW school holiday programs
      (https://www.sport.nsw.gov.au/sport-and-recreation-centres/school-holiday-programs),
      Sydney FC and Football NSW holiday clinics, tennis and basketball camps, Sydney
      Sixers games at the SCG (https://www.sydneysixers.com.au/) and the United Cup
      (https://www.unitedcup.com/).
    - Tech: Code Camp (https://codecamp.com.au/), library coding sessions and the
      Powerhouse.
    - Kids' theatre: Monkey Baa (https://www.monkeybaa.com.au/) and the Sydney Festival
      family program (https://www.sydneyfestival.org.au/).
  - Sitchu and the Sydney Olympic Park Authority's programs page block automated
    access, so use them only through search results.
  - Don't repeat an item that belongs in `son`, `daughter` or `family_fun`; during the
    holidays, holiday programs and camps go here.
- `local`: aim for 6–12 items of local news and events around the home suburb (see
  "Around the neighbourhood" in `interests.md`, and the private local context below if
  there is one).
  - Look at: City of Sydney news and What's On for Alexandria, Erskineville, Eveleigh,
    Redfern and Waterloo; public Facebook and Instagram posts from the council, venues
    and community groups that show up in web search; South Eveleigh's own events page; local news (City Hub,
    the Inner West Courier, SMH local stories); and the schools' public websites,
    newsletters and event calendars.
  - Events use the normal event fields. For **news** (something that happened or was
    announced, without a date to go to), set `"kind": "news"`, set `start` to the date
    it was reported, and keep it only if it was reported in the last 7 days.
  - For school events, name the school in `venue` and describe the event, but **never**
    mention a child, which child goes there, or anything about the family. Never write
    the home street address anywhere; refer to "home" instead.
  - For things within walking distance, set `trip` to something like "about 10 min walk".
  - If you find nothing for the schools, say so in `notes` (without naming them).
- `arts`: up to 12 music, theatre and show picks in Sydney (see "Music, theatre and
  shows" in `interests.md`): a mix of big tours, smaller gigs, theatre, comedy,
  exhibitions and family-friendly shows. Use `category` for the type (e.g. "Gig",
  "Theatre", "Musical", "Comedy", "Exhibition", "Family show").
  - Gig guides you can open directly: https://sydneymusic.net/ (the best all-round
    gig list), https://www.whatslively.com/ (gig announcements),
    https://www.giggedin.com/ and https://bondilines.com/ (dance music and club
    nights), and Humanitix, Moshtix, Oztix, Ticketek, Ticketmaster and Live Nation.
    Bandsintown, Resident Advisor and Songkick block automated access, so use them only
    through search results. Also check venue pages such as the Enmore Theatre, Metro
    Theatre, Factory Theatre, Oxford Art Factory, Lansdowne, Sydney Opera House and the
    ICC, and FBi Radio's and Time Out's gig picks.
  - Promoters announce tours first: Frontier Touring (https://www.frontiertouring.com/)
    and Live Nation (https://www.livenation.com.au/). Check both for new Sydney dates
    and pre-sale or on-sale times.
  - Listings and roundups: Time Out Sydney, Broadsheet, City of Sydney What's On
    (https://whatson.cityofsydney.nsw.gov.au/), Eventbrite and Humanitix. The Urban
    List blocks automated access, so use it only through search results.
  - Theatre deals: TodayTix (https://www.todaytix.com/sydney) for discounted and
    last-minute theatre tickets.
  - Theatre: Sydney Theatre Company, Belvoir, Griffin, Hayes Theatre, New Theatre,
    Flight Path, KXT (Kings Cross Theatre), the Old Fitz, Ensemble, Carriageworks,
    the Capitol, Lyric and Theatre Royal for big musicals.
  - Galleries and culture: check the what's-on pages of the Art Gallery of NSW, MCA,
    Powerhouse, Australian Museum, Museums of History NSW, State Library, Royal Botanic
    Garden and Chau Chak Wing Museum (these are what people's mailing lists bring), and
    the City of Sydney and Inner West Council what's-on pages.
  - Facebook and Instagram usually need a login, so they can't be read directly. Use
    web search results that quote public posts (search with site:facebook.com or
    site:instagram.com plus the venue or council name), then confirm the details on a
    page you can open, such as the venue or ticketing site.
  - Put big-tour on-sale dates that are more than a few weeks away in `horizon`.
- `live_sport`: up to 10 events in Sydney (football first, then tennis, rugby union,
  basketball; never AFL or NRL).
- `son`: up to 8 things for a 9-year-old boy (sport, gaming, running).
- `daughter`: up to 8 things for a 12-year-old girl (arts and crafts, books, matcha).
- `family_fun`: up to 12 fun things for a parent and kids (events, festivals, open
  days, school-holiday activities).
- `deals`: up to 12 good sales and pop-ups (see `interests.md`): sports gear and
  clothing, fun food, gaming, books, craft supplies, ticket deals, pop-up food
  stores, freebies and competitions. Online sales are fine. Use `start` for when the
  deal starts (today's date if it's already running) and `end` for when it finishes;
  put the discount in `summary` (e.g. "Up to 40% off football boots") and the price in
  `cost` where it applies. For online deals, set `venue` to "Online" and leave
  `transport`, `nearest_station` and `trip` as `null`.
- `groceries`: up to 16 of the best **healthy** items on special this week at
  Woolworths, Coles and Aldi (see `interests.md`). Half-price and big discounts first,
  spread across stores and food types.
  - Sources: the stores' weekly specials and catalogue pages (woolworths.com.au,
    coles.com.au, aldi.com.au "Special Buys" and catalogue), catalogue sites (SaleFinder,
    Lasoo, Catalogue.com.au, CatalogueAU), half-price trackers and roundups (OzBargain,
    news sites' "half-price specials this week" articles, which many outlets publish
    every Wednesday). Supermarket sites often block automated access; when they do, use
    the catalogue sites and roundups. Only list items you can see with a price for
    this week.
  - Weekly specials usually run Wednesday to Tuesday. Set `ends` to the last day of
    the special (YYYY-MM-DD).
- `horizon`: up to 15 huge events in the next 1–2 years.
  - Start from the previous run's list: keep entries that still apply, update any
    details that changed, and drop ones that are over.
  - Mark each entry's `status`: `"new"` (not in the previous list), `"updated"`
    (something important changed, such as a new ticket date) or `"unchanged"`.
  - Look for and list `key_dates`: ticket ballots, on-sale dates, registration
    deadlines and the event itself.
- `notes`: short notes for the reader. Use them for anything you couldn't confirm
  (e.g. "Sydney FC v Wellington kick-off time not yet announced"). Leave the list
  empty if there's nothing to say.

Don't repeat an item across sections. Put it where it fits best.

## Format of `data/briefing.json`

```json
{
  "generated_at": "2026-10-10T03:40:00+11:00",
  "teams": [
    {
      "id": "man-utd",
      "name": "Manchester United",
      "featured": true,
      "fixtures": [
        {
          "opponent": "Liverpool",
          "home": true,
          "competition": "Premier League",
          "kickoff": "2026-10-18T16:30:00+01:00",
          "time_confirmed": true,
          "venue": "Old Trafford",
          "broadcast": ["Stan Sport"],
          "preview": "<one sentence setting up the match>",
          "talking_points": [
            "<one punchy sentence about form or what's at stake>",
            "<one punchy sentence about team news, e.g. a key player doubtful>"
          ],
          "url": "https://www.manutd.com/en/matches/fixtures-and-results"
        }
      ]
    },
    { "id": "sydney-fc", "name": "Sydney FC", "featured": false, "fixtures": [] }
  ],
  "big_matches": [
    {
      "title": "Real Madrid v Barcelona",
      "sport": "Football",
      "competition": "LaLiga (El Clásico)",
      "kickoff": "2026-10-25T16:15:00+01:00",
      "time_confirmed": true,
      "broadcast": ["beIN Sports"],
      "why": "First Clásico of the season, top two separated by a point.",
      "talking_points": ["<one punchy sentence>"],
      "url": "https://..."
    }
  ],
  "live_sport": [
    {
      "title": "Matildas v Brazil",
      "category": "Football",
      "start": "2026-10-28T19:30:00+11:00",
      "end": null,
      "when": null,
      "venue": "Allianz Stadium",
      "suburb": "Moore Park",
      "transport": "light rail",
      "nearest_station": "Moore Park",
      "trip": "about 25 min from Redfern",
      "cost": "From $35",
      "summary": "International friendly.",
      "url": "https://..."
    }
  ],
  "days": [
    {
      "date": "2026-10-10",
      "weather": "Sunny, 27°",
      "picks": [
        {
          "title": "<a pick for the day>",
          "time": "10am–3pm",
          "where": "<place>, near <station>",
          "why": "<one short sentence>",
          "who": "Everyone",
          "url": "https://..."
        }
      ]
    }
  ],
  "holidays": [],
  "local": [
    {
      "title": "Sydney Park playground reopens",
      "kind": "news",
      "category": "News",
      "start": "2026-10-08",
      "end": null,
      "when": null,
      "venue": "Sydney Park",
      "suburb": "Alexandria",
      "transport": null,
      "nearest_station": null,
      "trip": "about 15 min walk",
      "cost": null,
      "summary": "The upgraded playground has reopened after six months of works.",
      "url": "https://..."
    }
  ],
  "arts": [],
  "son": [],
  "daughter": [],
  "family_fun": [],
  "deals": [],
  "groceries": [
    {
      "item": "Blueberries 125g punnet",
      "store": "Woolworths",
      "price": "$2.50",
      "was": "$5.00",
      "saving": "Half price",
      "note": null,
      "ends": "2026-10-13",
      "url": "https://..."
    }
  ],
  "horizon": [
    {
      "title": "Rugby World Cup 2027",
      "category": "Rugby union",
      "start": "2027-10",
      "end": "2027-11",
      "location": "Australia (final in Sydney)",
      "status": "unchanged",
      "key_dates": [
        { "date": "2027-02", "label": "General ticket sale opens" }
      ],
      "notes": "Sign up on the official site for ballot alerts.",
      "url": "https://..."
    }
  ],
  "notes": []
}
```

Field rules:

- `generated_at`: the current time, ISO 8601 with offset.
- Event `start` and `end` (sections other than `teams`, `big_matches` and `horizon`):
  either a date `YYYY-MM-DD` or an ISO 8601 datetime with offset. `end` is optional
  (use `null`). For something that runs over several days with set hours, give the
  date range and describe the hours in `when` (e.g. "Weekends 10am–4pm").
- `transport`: one of `"train"`, `"metro"`, `"light rail"`, `"ferry"`, or `null` for
  walking distance.
- `kind`: optional. Use `"news"` for local news items (see `local`).
- `book_by`: optional, `YYYY-MM-DD`. The date to book by, for anything that needs
  booking ahead (see `holidays`).
- `cost`: short text like `"Free"`, `"From $25"` or `"$10 kids"`. Use `null` if unknown.
- Horizon `start`, `end` and key-date `date`: `YYYY`, `YYYY-MM` or `YYYY-MM-DD`,
  whichever is as precise as is actually known.
- Keep `summary`, `why`, `preview` and `notes` text to one or two short sentences.
- `preview` and `talking_points` are optional on fixtures and big matches; leave them
  out (or empty) rather than guess.
