# © 2026 Mousa International Software House. All rights reserved.
"""The "Station profile" text of a station page: written only from what the directory really knows about the
station (its place, rank among its neighbours, stream, styles), plus short hand-written notes on each style.
No claim is made that the directory does not hold: nothing about the station's history, staff or schedule."""
import json
import os

_GENRES = {
    "pop": "Pop stations lean on melodic, radio-friendly songs from current and recent charts, usually with short presenter breaks.",
    "rock": "Rock stations centre on guitar-driven music, from classic rock favourites to newer alternative releases.",
    "classic rock": "Classic rock stations play the guitar-led hits of the 1960s to 1990s that many listeners grew up with.",
    "hits": "A hits format repeats the most popular songs of the moment, so the same favourites come round often.",
    "news": "News stations carry bulletins, interviews and discussion; the content is mainly speech and changes through the day.",
    "talk": "Talk stations are built around conversation, call-ins and discussion rather than music.",
    "jazz": "Jazz stations play improvised and swing-based music, from standards and bebop to smooth modern jazz.",
    "classical": "Classical stations broadcast orchestral, chamber and solo works, often with notes about the piece being played.",
    "dance": "Dance stations play beat-led electronic music made for movement, usually at a steady tempo.",
    "electronic": "Electronic stations play synthesiser and computer-made music, from ambient to club tracks.",
    "house": "House music is a four-on-the-floor dance style, usually between 120 and 130 beats per minute.",
    "techno": "Techno is repetitive, machine-driven dance music, often built from long mixes.",
    "hip hop": "Hip hop stations play rap and beat-based music, often mixed with R&B.",
    "rap": "Rap stations are centred on spoken-rhythm vocals over beats.",
    "r&b": "R&B stations play rhythm-and-blues and soul-influenced vocal music.",
    "country": "Country stations play story-led songs with guitar, fiddle and steel guitar sounds.",
    "folk": "Folk stations play traditional and acoustic music, often tied to a region's own songs.",
    "oldies": "Oldies stations replay popular songs from past decades, mostly the 1950s to 1980s.",
    "80s": "An 80s station plays chart music, synth-pop and rock from that decade.",
    "90s": "A 90s station plays the pop, rock and dance hits of that decade.",
    "reggae": "Reggae stations play Jamaican rhythms, with a strong off-beat and a relaxed tempo.",
    "latin": "Latin stations play Spanish and Portuguese-language pop, salsa, reggaeton and related styles.",
    "salsa": "Salsa stations play Caribbean dance music built on percussion and brass.",
    "blues": "Blues stations play twelve-bar songs and guitar-led music rooted in the American South.",
    "metal": "Metal stations play heavy, loud guitar music across many sub-styles.",
    "punk": "Punk stations play fast, short, high-energy songs.",
    "indie": "Indie stations play music from independent labels and newer artists.",
    "alternative": "Alternative stations play rock that sits outside the mainstream charts.",
    "lounge": "Lounge stations play relaxed, low-tempo music suited to background listening.",
    "chillout": "Chillout stations play calm, slow electronic and ambient music.",
    "ambient": "Ambient stations play slow, atmospheric sound with little or no beat.",
    "world": "World music stations play traditional and modern music from many countries.",
    "gospel": "Gospel stations play Christian worship and choir music.",
    "christian": "Christian stations play worship music, teaching and religious talk.",
    "religion": "Religious stations broadcast prayer, readings, teaching and devotional music.",
    "islamic": "Islamic stations broadcast Quran recitation, lectures and devotional programmes.",
    "quran": "Quran stations broadcast recitation of the Quran, often around the clock.",
    "bollywood": "Bollywood stations play songs from Hindi-language films, from classics to new releases.",
    "hindi": "Hindi stations broadcast in Hindi, with film songs, talk and news.",
    "urdu": "Urdu stations broadcast in Urdu, with songs, ghazals, talk and news.",
    "ghazal": "Ghazal stations play poetry set to slow, melodic music, mostly in Urdu.",
    "arabic": "Arabic stations broadcast music, talk and news in Arabic.",
    "turkish": "Turkish stations broadcast pop, folk and talk programmes in Turkish.",
    "sports": "Sports stations carry live commentary, scores and discussion.",
    "kids": "Children's stations play songs and stories made for young listeners.",
    "soundtrack": "Soundtrack stations play film, game and TV music.",
    "easy listening": "Easy listening stations play soft, familiar songs at a gentle pace.",
    "variety": "A variety format mixes many styles instead of keeping to one.",
    "music": "A general music format plays songs from several styles.",
}

_CODECS = {
    "MP3": "MP3 is the most widely supported stream format and plays in every browser.",
    "AAC": "AAC gives good sound at a lower bitrate than MP3, which saves mobile data.",
    "AAC+": "AAC+ is built for low bitrates, so it sounds acceptable even on a weak connection.",
    "OGG": "OGG is an open audio format that gives good quality for its size.",
}


def stream_note(st):
    """Plain facts about the stream: quality band, codec and how much data an hour of listening uses (kbps x 3600 / 8)."""
    try:
        kbps = int(st.get("bitrate") or 0)
    except (TypeError, ValueError):
        kbps = 0
    out = []
    if kbps:
        mb = round(kbps * 3600 / 8 / 1000)
        band = "low" if kbps < 64 else "standard" if kbps < 160 else "high"
        out.append(f"The stream runs at {kbps} kbps, which is {band} quality. One hour of listening uses about {mb} MB, "
                   + ("so it suits a slow or limited mobile connection." if kbps < 96
                      else "so on mobile data it is better to listen over Wi-Fi if your plan is small." if kbps >= 160
                      else "which is gentle on a mobile data plan."))
    codec = (st.get("codec") or "").upper()
    if codec in _CODECS:
        out.append(_CODECS[codec])
    return " ".join(out)


def style_notes(st, limit=3):
    """A short note for each of the station's own styles that we have written about (never more than `limit`)."""
    notes = []
    for tag in (st.get("tags") or "").split(","):
        tag = tag.strip().lower()
        if tag in _GENRES and _GENRES[tag] not in [n for _, n in notes]:
            notes.append((tag, _GENRES[tag]))
        if len(notes) >= limit:
            break
    return notes


def standing(st, app=None):
    """Where the station stands among the stations from its own region and country (by recent plays), or ''."""
    from . import directory
    stats = directory.region_stats(st, app=app)
    if not stats:
        return ""
    where_state = ", ".join(x for x in [st.get("state"), st.get("country")] if x)
    out = []
    if stats.get("state_total", 0) > 1 and st.get("state"):
        out.append(f"Among the {stats['state_total']:,} stations we list from {where_state}, {st['name']} ranks "
                   f"number {stats['state_rank']:,} by recent plays.")
    if stats.get("country_total", 0) > 1 and st.get("country"):
        out.append(f"In {st['country']} as a whole it ranks number {stats['country_rank']:,} of {stats['country_total']:,} listed stations.")
    return " ".join(out)


def extra_faqs(st, others):
    """More question-and-answer pairs for the most listened stations, each from a fact the directory holds."""
    name, out = st["name"], []
    if st.get("country"):
        where = ", ".join(x for x in [st.get("state"), st.get("country")] if x)
        out.append((f"Where is {name} based?", f"{name} is listed as broadcasting from {where}."))
    if st.get("language"):
        out.append((f"What language is {name} in?", f"{name} broadcasts in {st['language']}."))
    note = stream_note(st)
    if note:
        out.append((f"What is the stream quality of {name}?", note))
    if st.get("votes") or st.get("clicks"):
        bits = [f"{st['votes']:,} listener votes" if st.get("votes") else "", f"{st['clicks']:,} recent plays" if st.get("clicks") else ""]
        out.append((f"How popular is {name}?", f"Worldwide, {name} has " + " and ".join(b for b in bits if b) + " on the public station directory."))
    if others:
        out.append((f"Which stations are similar to {name}?", "Listeners also try " +
                    (", ".join(others[:-1]) + " and " + others[-1] if len(others) > 1 else others[0]) + "."))
    return out
