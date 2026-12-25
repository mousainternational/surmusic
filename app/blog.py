"""Guides and articles (the /blog section). Plain data: edit the text here, nothing else needs to change."""
import re

AUTHOR = "The Sur Music team"

POSTS = [
    {
        "slug": "listen-quran-radio-online-free",
        "title": "How to Listen to Quran Radio Online, Free, on Any Device",
        "description": "A simple guide to live Quran radio on your phone or computer: how to pick a station, what to do when one stops, and a few habits that make it easier.",
        "date": "2026-11-01",
        "tag": "Quran",
        "minutes": 4,
        "body": """Plenty of people start the morning with a recitation playing in the background. Plenty more put it on while cooking, driving or falling asleep. A live Quran station is the easiest way to do that, because there is nothing to download and nothing to line up. You press play and it keeps going.

Here is how to get the most out of it.

## Start from the list, not a search

Open the [Quran radio page](/genre/quran) and you will see live stations from different countries. Every one of them is run by someone else: an institution, a mosque or a broadcaster. We only list them. Tap a name and the recitation usually starts within a few seconds.

If you are not sure which to pick, give three of them a minute each. Reciters differ a lot. Some read slowly and with long pauses, some are quicker, and some stations play a translation between recitations. You will know what suits you almost at once.

## Listen for a minute before you settle

Names can be misleading. A station called "Quran" may turn out to be a talk channel, and a lecture station may switch to recitation in the evening. If it is not what you wanted, go back to the list and try the next one. It costs nothing.

## Keeping it going while you do something else

On a computer, leave the tab open and use other tabs as normal. The audio carries on. Inside Sur Music, moving to another page does not restart the station either, so you can open a [country page](/radio-stations) or the [Islamic page](/genre/islamic) without losing what you are hearing.

Phones are less predictable. Some of them pause a browser as soon as the screen locks, mostly because of battery saving. If that happens to you, look in your phone's battery settings and allow your browser to run in the background.

## How much data does it use?

A typical radio stream uses somewhere between 30 and 60 MB an hour. On home Wi-Fi that is nothing. On a small mobile data package it adds up if you leave it on all day, so it is worth switching to Wi-Fi for the long sessions.

## When a station stops

Live streams go down now and then. The station might be doing maintenance, or its server might be busy. Nothing on your side is broken. Try a different station from the same list, and if you are curious about the reasons, we wrote a short guide on [why a radio station keeps stopping](/blog/radio-station-keeps-stopping-fixes).

## A few small habits

- Keep the volume low at night. Recitation is easy to fall asleep to, but a sudden loud station after an ad break is not.
- Make a short list of the two or three stations you come back to. With a free account you can tap the star next to a station to save it as a favourite.
- Try the same recitation at different times. A slow reading is lovely in the morning and a faster one suits a car journey better. There is no right answer.

A last word on trust: because other people run these stations, we cannot promise what they will broadcast on a particular day. If you ever hear something that does not belong on a Quran station, [tell us](/contact) and we will look at it.""",
    },
    {
        "slug": "listen-to-home-country-radio-abroad",
        "title": "Missing Home? How to Listen to Your Country's Radio From Abroad",
        "description": "How to find live radio stations from your home country when you live somewhere else, including regional languages, news and music.",
        "date": "2026-11-01",
        "tag": "Guide",
        "minutes": 4,
        "body": """Anyone who has lived far from home knows the small things you miss. Not the big events, but the voice of a presenter you grew up with, the ads for shops you know, a song that every taxi in your city used to play.

Radio is one of the easiest ways to get a little of that back. These stations already broadcast online, and you can listen from anywhere.

## Begin with your country page

We have a page for countries all over the world. Start with yours, for example [Pakistan](/country/pakistan), [India](/country/india), the [UK](/country/uk), the [USA](/country/usa), [Canada](/country/canada) or [Australia](/country/australia). If your country is not in that list, the [full list](/radio-stations) is grouped by region.

Only countries that actually have stations to play get a page, so if you see yours, it has something for you.

## Look for your language, not just your country

Many people do not want "radio from India", they want a Malayalam or Punjabi station. We keep language and music pages for this:

- [Punjabi](/genre/punjabi), [Pashto](/genre/pashto) and [Sindhi](/genre/sindhi)
- [Bengali](/genre/bengali), [Malayalam](/genre/malayalam) and [Gujarati](/genre/gujarati)
- [Persian](/genre/persian) and [Arabic](/genre/arabic)

These stations are often not in the capital city at all. A small FM station in a regional town can be the one that sounds most like home.

## Use the news stations, but check the clock

If you want to stay close to what is happening back home, live news and talk stations are good for that. Remember the time difference. A morning show in Lahore is the middle of the night in New York, and the station you want might be playing a repeat when you tune in.

## Why some stations will not play for you

A few stations only allow listeners from their own country. This is the station's choice, usually because of licensing for music or sport. If one refuses to play, it is not a fault in your phone or in our site. Try another station from the same page, and you will usually find several that work anywhere.

## Small tips from the other side of the world

- Search by the name of your city or a station you remember. The [search page](/search) works with names and places.
- Sunday and festival days often have special programmes. It is worth leaving a favourite station on during Eid or Diwali, whichever you celebrate.
- If you live with family, put the radio on a speaker in the kitchen. It is surprising how much it changes the feel of a house.

Radio does not replace home, but it makes the distance feel a bit smaller. If there is a station from your country that you cannot find here, [send us its name](/contact) and we will try to add it.""",
    },
    {
        "slug": "radio-for-blind-low-vision-listeners",
        "title": "Internet Radio for Blind and Low-Vision Listeners",
        "description": "How to use Sur Music with a screen reader or the keyboard alone: shortcuts, the quickest way to find stations, and what to do if something does not work.",
        "date": "2026-11-01",
        "tag": "Accessibility",
        "minutes": 4,
        "body": """Radio was made for the ears, so it should be the easiest thing in the world to use without sight. In practice, many radio websites are full of unlabelled buttons and pop-ups that a screen reader cannot make sense of.

We have tried to build Sur Music so that you can find a station and play it without a mouse and without seeing the screen. This guide explains how it works, and where it may still let you down.

## What to expect with a screen reader

It works with TalkBack on Android, VoiceOver on iPhone and Mac, and NVDA or JAWS on Windows. Every station is a button that says what it is, for example "Play BBC Radio 4". The star button says "Save" followed by the station name and "to favourites".

When a station starts, stops or goes offline, your screen reader says so, with the station name. If you open another page on our site, the music keeps playing and your screen reader announces the new page title, so you always know where you are.

At the top of every page there is a "Skip to content" link, which takes you past the menu.

## Keyboard shortcuts

These work on a computer when you are not typing in a box:

| Key | What it does |
| --- | --- |
| K | Play or pause |
| N | Next station |
| B | Previous station |
| M | Mute or unmute |
| Alt + Up or Down | Volume up or down |
| / | Jump to the search box |

Some screen readers use single letters for their own commands. If a shortcut does nothing, switch to focus mode or forms mode (in NVDA, that is Insert + Space) and try again.

## The fastest way to find something to listen to

Scrolling through a long list is tiring. Use these instead:

1. The [all stations page](/radio-stations) lists every country and type under headings, so you can jump from heading to heading.
2. [News](/genre/news), [talk](/genre/talk), [world news](/genre/english-news) and [sports](/genre/sports) stations are easy to follow without any picture.
3. Your own country's page, for example [the UK](/country/uk), [the USA](/country/usa) or [Pakistan](/country/pakistan).
4. The [search page](/search) if you know a name or a city.

## Listening with the screen off

On Android, the Sur Music app can keep playing with the screen locked and responds to headset and Bluetooth buttons. On a computer, music on our site continues while you use other tabs. See the [apps page](/download) for what is available.

## What we have not got right yet

We test with labelled buttons and the keyboard, and we fix what we find. But real listeners find things we miss, and we would rather hear it from you than guess. If a button has no name, a shortcut clashes with your reader, or a page is confusing, please [write to us](/contact). Accessibility problems go to the front of the queue.""",
    },
    {
        "slug": "radio-station-keeps-stopping-fixes",
        "title": "Why Does My Online Radio Keep Stopping? Easy Fixes",
        "description": "The most common reasons a live radio stream stops or buffers, and what you can do about each one, from changing station to phone battery settings.",
        "date": "2026-11-01",
        "tag": "Help",
        "minutes": 4,
        "body": """You press play, the music starts, and a minute later it goes quiet. It is annoying, and it is usually not a problem with your phone or computer. Here are the things that most often cause it, starting with the likeliest.

## 1. The station itself is having trouble

This is the most common reason by far. Every live station is run by its own broadcaster. Sur Music does not own the streams, we play them. When a station restarts its server, does maintenance or is simply overloaded, the stream drops for everyone listening.

What to do: pick another station from the same page. Wait a few minutes and the first one is often back.

## 2. Your internet connection wobbles

Radio needs a steady connection more than a fast one. A weak Wi-Fi signal or a patchy mobile network causes gaps, and that is when you hear stopping and starting.

What to do: move closer to the router, or switch between Wi-Fi and mobile data and see which is steadier. Turning a VPN off sometimes helps too, because a VPN adds distance between you and the station.

## 3. Your phone is saving battery

Many phones stop apps that run quietly in the background, and a browser playing audio can be one of them. This shows up as the music stopping a few minutes after the screen locks.

What to do: in your phone's battery settings, find your browser and allow it to run in the background without limits.

## 4. The browser needs you to press play

Browsers will not start sound by themselves until you have tapped or clicked something. If you open a page and nothing plays, that is the reason, and it is on purpose, to stop websites from blasting noise at you.

What to do: press the play button once.

## 5. A station that changed its setup

Browsers refuse to play insecure audio on a secure page, so we only list stations with a secure stream. A station can still change its setup later, for example by moving to a new address, and then it stops working until we notice.

What to do: try another station. If you want us to look at a particular one, [tell us its name](/contact).

## 6. Bluetooth and other sound apps

If your sound switches between a speaker and headphones, or another app takes over the audio, the radio can pause. Close other audio apps and reconnect the Bluetooth device.

## A quick checklist

1. Try a different station.
2. Press play again or refresh the page.
3. Switch between Wi-Fi and mobile data.
4. Check your phone's battery and background settings.
5. Update your browser.

If a station is dead for days, that is useful to know. [Send us the name](/contact) and we will check it, and remove it if it has really gone. For something to listen to in the meantime, try [Quran](/genre/quran), [news](/genre/news) or [jazz](/genre/jazz), where there are usually plenty of backups.""",
    },
    {
        "slug": "qawwali-and-naat-for-new-listeners",
        "title": "Qawwali and Naat: A Short Guide for New Listeners",
        "description": "What qawwali and naat are, how they differ, what to listen for if you are new to them, and where to hear both live on the radio.",
        "date": "2026-11-01",
        "tag": "Music",
        "minutes": 5,
        "body": """If you grew up in Pakistan, India or Bangladesh, you probably know qawwali and naat without ever having been taught what they are. If you did not, they can be hard to get into. The language is unfamiliar, the pieces are long, and nobody tells you what to listen for.

This is a short guide for the curious, and for anyone who wants to explain these to a friend.

## What is qawwali?

Qawwali is devotional music from the Sufi tradition of South Asia. It is sung by a lead singer with a group of supporting voices, who repeat lines and answer him, and it is driven by harmonium, tabla or dholak and a lot of hand-clapping. Tradition links the form with Amir Khusrau, the poet and musician of Delhi, more than seven hundred years ago.

A qawwali is not a song with a verse and a chorus. It starts slowly, sometimes with a long wordless introduction, then builds. A single line of poetry can be repeated and turned over for minutes, each time with a different feeling, until the room, or the audience, is carried along with it. That is why the pieces are long. They are supposed to take you somewhere.

Names you will hear again and again include Nusrat Fateh Ali Khan, who brought qawwali to listeners all over the world, and the Sabri Brothers. Abida Parveen is closely tied to Sufi kalam and kafi, which is related music, usually without the full qawwali party.

## What is naat?

A naat is poetry in praise of the Prophet Muhammad (peace be upon him), recited or sung. It is a different thing from a hamd, which praises God. Many naats are sung with very little music, or none, so the voice and the words are what you hear. Naats are written in Urdu, Punjabi, Pashto, Arabic and many other languages, so one naat can sound very different from another.

People listen to naat at home during Rabi ul Awwal and Ramadan, at gatherings, and simply when they want something calm. It is considered a matter of respect and love, so it tends to be quiet and gentle in a way that qawwali, with its energy, is not.

## How to start listening

1. **Give a qawwali ten minutes.** The first two can feel slow. By the fifth, you will understand why people stay for an hour.
2. **You do not need every word.** Even without Urdu or Punjabi, the rhythm and the voices carry the feeling. Many listeners follow the meaning over time.
3. **Try different voices.** Some people like the powerful, almost operatic sound of Nusrat Fateh Ali Khan. Others prefer a softer, gentler reciter. Both are good.
4. **Use the radio for discovery.** A live station plays things you would never have searched for, which is a good way to find a favourite.

## Where to listen

- [Qawwali radio](/genre/qawwali): live stations playing qawwali around the clock.
- [Islamic radio](/genre/islamic): naat sharif, hamd, nasheed, bayan and dars.
- [Sufi music radio](/genre/sufi): Sufi kalam, kafi and more.
- [Ghazal radio](/genre/ghazal): if you like the poetry but want something lighter.

Open any of them, press play, and let it run while you do something else. That is how most people find their way in. If you find a station you love, tell a friend, and if there is one you think we are missing, [send it to us](/contact).""",
    },
]

from .blog_world import POSTS as _WORLD_POSTS

POSTS += _WORLD_POSTS
from .blog_more1 import POSTS as _MORE1  # noqa: E402
from .blog_more2 import POSTS as _MORE2  # noqa: E402
from .blog_more3 import POSTS as _MORE3  # noqa: E402
from .blog_more4 import POSTS as _MORE4  # noqa: E402
POSTS += _MORE1 + _MORE2 + _MORE3 + _MORE4
BY_SLUG = {p["slug"]: p for p in POSTS}


def posts_sorted():
    return sorted(POSTS, key=lambda p: p["date"], reverse=True)


def related(slug, n=3):
    return [p for p in posts_sorted() if p["slug"] != slug][:n]


# The owner (Dec 2026): in these two long guides keep the text as it is, but only the first few links stay inside the
# sentences; the other pages they name are listed together under the guide, like cards.
CARD_LINK_POSTS = {"asian-radio-online-kpop-and-more", "podcasts-by-topic-speaker-and-faith-guide",
                   "indian-radio-online-by-language", "ramadan-radio-and-podcasts", "radio-for-elderly-parents"}
INLINE_LINK_MAX = 5
_MD_LINK = re.compile(r"\[([^\]]+)\]\((/[^)\s]+)\)")


def split_links(post):
    """(body, [(href, words)]): the body with at most INLINE_LINK_MAX links left inline (the words of the others stay,
    unlinked), and the pages that were unlinked, once each, for a list under the guide. Other guides are unchanged."""
    if post["slug"] not in CARD_LINK_POSTS:
        return post["body"], []
    kept, cards, seen = [0], [], set()

    def one(m):
        words, href = m.group(1), m.group(2)
        if kept[0] < INLINE_LINK_MAX:
            kept[0] += 1
            seen.add(href)
            return m.group(0)
        if href not in seen:
            seen.add(href)
            cards.append((href, words))
        return words
    return _MD_LINK.sub(one, post["body"]), cards
