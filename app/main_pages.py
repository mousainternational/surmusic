# © 2026 Mousa International Software House. All rights reserved.
"""The pages the site offers to search engines, and the long hand-written text of each main category.

The owner (Dec 2026): few strong pages instead of thousands of thin ones. One page per category with a lot of real
text. Every other page still opens for visitors, but it says "noindex, follow" and is not in the sitemap.
listed(path) is the one place that decides."""

# One page per category: the path and the name used in links between them.
MAIN = [
    ("/genre/quran", "Quran radio"),
    ("/genre/naat", "Naat radio"),
    ("/genre/islamic", "Islamic radio"),
    ("/genre/qawwali", "Qawwali radio"),
    ("/genre/news", "News radio"),
    ("/genre/sports", "Sports and cricket radio"),
    ("/genre/health", "Health radio"),
    ("/genre/education", "Education radio"),
    ("/genre/kids", "Kids radio"),
    ("/podcasts", "Podcasts"),
    ("/genre/music", "Music radio"),
    ("/bollywood", "Bollywood and Hindi songs"),
    ("/lollywood", "Pakistani and Urdu songs"),
    ("/hollywood", "English hits"),
    ("/genre/punjabi", "Punjabi radio"),
    ("/genre/ghazal", "Ghazal radio"),
    ("/genre/relax-sleep", "Relax and sleep sounds"),
    ("/country/pakistan", "Pakistan FM radio"),
]
CORE = {"/", "/radio-stations", "/download", "/about", "/contact", "/faq", "/for-stations", "/accessibility", "/my-music",
        "/reviews", "/blog", "/privacy", "/terms", "/disclaimer", "/donation-disclaimer", "/cookies", "/donate"}
MAIN_PATHS = {p for p, _ in MAIN}


def listed(path):
    """True when a page is offered to search engines. Station pages decide for themselves (see public.station_page)."""
    path = (path or "/").split("?")[0]
    if path in CORE or path in MAIN_PATHS or path.startswith(("/blog/", "/station/")):
        return True
    parts = path.strip("/").split("/")
    if len(parts) == 2 and parts[0] == "podcasts" and parts[1].isdigit():
        return True                                         # a podcast show: people search for it by name
    return len(parts) == 2 and parts[0] == "country"        # one page per country; its cities and regions are not listed


def others(path):
    """Links from one main page to the rest, so a listener and Google can walk between them."""
    return [(p, n) for p, n in MAIN if p != path]


ARTICLES = {
    "/genre/quran": """## Listening to the Quran on the radio

People put Quran radio on for different reasons. Some follow along with an open mushaf. Some leave it playing in the kitchen before Fajr, or in a shop before the first customer walks in. In many homes it is simply the first sound of the day.

The stations on this page broadcast recitation day and night. You press play and the recitation is already going on, just like an ordinary radio. You cannot choose the surah, and many people like that part. You hear passages you would not have picked yourself.

## Who you will hear

A few voices come up again and again on Quran stations. Abdul Basit Abdul Samad is known for long breaths and a slow, high style that people still play at gatherings. Mahmoud Khalil al-Husary recites clearly and evenly, which is why teachers send students to him. Muhammad Siddiq al-Minshawi has a softer, sadder tone. From the Gulf you will often hear Abdul Rahman al-Sudais, Saud al-Shuraim, Maher al-Muaiqly and Mishary Alafasy.

Some stations stay with one reciter all day. Others change after every surah. The station name usually tells you which kind it is.

## Murattal, mujawwad and translation

Murattal is the steady, measured style. It suits memorising and daily listening. Mujawwad is slower and more melodic, with long pauses, and it is the style you hear at special recitations.

If you want to understand the words as well, look for a translation station. These play a few verses in Arabic and then the meaning in Urdu, English, Hindi, Bengali or another language. It takes longer to get through a surah, but it is a good way to start if Arabic is not your language.

## Radio from Makkah, Madinah and Cairo

Many listeners look for Quran radio from Saudi Arabia or Egypt. Cairo has had a national station only for the Quran since 1964, and it is still one of the best known in the world. Broadcasts from Saudi Arabia carry recitation from the two holy mosques. When these stations offer a stream that works in a browser, you will find them in the list above.

## Small things that help

- For sleep, use the timer in the player. It can stop the sound after 15, 30, 60 or 90 minutes.
- Keep the volume a little lower than music. A single voice carries further than you expect.
- If a station goes quiet, wait a minute before changing. Some leave a real pause between surahs.
- On slow internet choose a station with a lower bitrate. Recitation still sounds clear at 48 or 64 kbps.

If you also listen to naat, there is a [separate page for naat stations](/genre/naat). Lectures and bayan are on the [Islamic radio page](/genre/islamic).""",

    "/genre/naat": """## What plays on naat radio

A naat is a poem in praise of the Prophet Muhammad, peace be upon him, usually sung without the instruments you would expect in ordinary music. A hamd is a poem in praise of Allah. On most naat stations you hear both, along with durood and Arabic nasheeds.

The tradition is old and it lives in many languages. Urdu and Punjabi naat are the ones most people in Pakistan and India grew up with. There are also beautiful collections in Arabic, Persian, Sindhi, Pashto and Bengali.

## Voices people ask for

Qari Waheed Zafar Qasmi is still the voice many older listeners remember from television and school functions. Muzaffar Warsi wrote and read his own work, and people know his lines by heart even when they have forgotten his name. Umme Habiba recorded naats that are still played at home gatherings.

Junaid Jamshed left pop music and brought a new audience to naat. Owais Raza Qadri made the mehfil style popular, with the crowd joining the refrain. Among younger listeners Hafiz Tahir Qadri and Atif Aslam's recitations are common requests.

A radio station picks the order for you, so you may hear one of these and then someone you have never come across. That is a good way to find new naat khwans.

## When people listen

Naat stations get busier on Thursday night and Friday, and again in Rabi ul Awwal and Ramadan. During Ramadan some stations change their schedule around sehri and iftar and add live programmes from mosques and studios.

If you are abroad, remember that a station follows the clock of its own city. A programme for iftar in Lahore will reach you in the afternoon in London and in the morning in Toronto.

## Naat for children

Children learn naat quickly because the refrain comes back again and again. Pick one short naat and play it a few times during the week. It does not need to be a lesson. Leave it on while they are drawing or in the car, and after a few days they will be singing it.

## If only a few stations are playing

There are fewer pure naat stations than music stations, and some of them are run by one person or a small mosque. They go offline now and then. Our list shows only the ones that are working at the moment, so it can be shorter on some days.

When you want more, try the [Quran radio page](/genre/quran), the [Islamic radio page](/genre/islamic), or stations from [Pakistan](/country/pakistan). Many general Pakistani stations play naat in the early morning. You can also search the [podcasts](/podcasts) for the name of a naat khwan and play the recordings from the start.""",

    "/genre/islamic": """## Talks, lessons and bayan, live

This page is for people who want to listen and learn. The stations here carry bayan, tafsir, hadith lessons, question and answer programmes and Friday sermons. Many of them mix in recitation and nasheed between the talks.

They come from many countries. You will find Urdu programmes from Pakistan and India, English talks from Britain, South Africa and North America, and Arabic lessons from the Gulf and Egypt. Stations in Bengali, Turkish, Indonesian and Somali appear too.

## Finding something that suits you

Start with the language. A lesson you half understand is tiring after ten minutes. Then think about the kind of programme.

- **Tafsir** goes through the Quran and explains it, a few verses at a time. It rewards you when you come back every day.
- **Hadith lessons** are often shorter and fit well into a drive.
- **Question programmes** are the easiest to start with. Someone calls with an ordinary problem and a scholar answers it.
- **Bayan** is a longer talk, often recorded at a gathering, with stories and advice.

Stations follow different schools of thought. We list them by what they broadcast and do not put any of them ahead of the others. If a talk raises a question about your own situation, ask a scholar you trust.

## Radio in Ramadan

More people search for Islamic radio in Ramadan than at any other time of the year. In Britain, many towns even have a temporary Ramadan station on FM. Online you can hear taraweeh from different countries, daily summaries of the juz, and advice about fasting for people with an illness or a long working day.

Plan for time zones. If you want a programme at the hour of iftar, choose a station from your own country, or one close to it.

## For new Muslims and curious listeners

English stations in Britain, South Africa and the United States are a good place to begin. The hosts are used to explaining basic words, and calls from beginners are common. Listening for a week will teach you the vocabulary faster than reading a list of terms.

You do not need an account and nobody is told what you listen to. Press play, and change the station when you like.

## Radio or podcast?

Radio is good company. A podcast is better when you want to follow one speaker from the first lesson to the last, because you can pause and return. We have both: the live stations are on this page, and recorded lectures are in [podcasts](/podcasts).

For recitation only, go to [Quran radio](/genre/quran). For poetry in praise of the Prophet, go to [naat radio](/genre/naat).""",

    "/genre/qawwali": """## Music that takes its time

A qawwali does not start with a bang. The harmonium finds the note, the tabla waits, and the lead singer repeats a line as if testing it. Ten minutes later the whole party is clapping and the same line means something else. This is why qawwali works so well on radio. You let it run.

It grew up around the Sufi shrines of South Asia. The poet Amir Khusrau, who lived in Delhi about seven hundred years ago, is traditionally given the credit for shaping it, and his verses are still sung.

## The singers to know

**Nusrat Fateh Ali Khan** carried qawwali to concert halls around the world. If you know only one name, it is probably his. Listen for the sargam, where he drops the words and races through the notes.

**The Sabri Brothers**, Ghulam Farid and Maqbool, are the voices behind "Tajdar-e-Haram" and "Bhar Do Jholi Meri". Their sound is rougher and very direct.

**Aziz Mian** was half singer, half debater. His long pieces are full of arguments with himself and with heaven.

**Rahat Fateh Ali Khan**, Nusrat's nephew, sings both qawwali and film songs. **Fareed Ayaz and Abu Muhammad** keep the older Delhi style alive, and **Amjad Sabri** brought his family's songs to a new generation before his death in 2016.

## How a qawwali evening is built

A traditional programme has an order. It opens with a hamd in praise of Allah, then a naat, then a manqabat in honour of a saint or of Hazrat Ali. After that come ghazals and Sufi verses in Urdu, Persian, Punjabi or Purbi, often with love and longing as their subject. The wine and the beloved in these poems are usually symbols.

Once you know this order, a long radio session is easier to follow.

## Where to hear it on radio

Stations that play only qawwali are rare and they come and go. Our list shows the ones that are on air now, so some days it is short. Sufi stations and general Pakistani stations also play qawwali, mostly on Thursday nights, which is the traditional night at the shrines.

If you find nothing that suits you, try the [Pakistani radio page](/lollywood) in the evening or the [ghazal stations](/genre/ghazal), where the same poets turn up in a quieter setting. Religious listeners may prefer [naat radio](/genre/naat).

## A tip for first-time listeners

Do not judge it by the first two minutes. Pick a recording longer than fifteen minutes, sit down with it once, and wait for the clapping to change speed. Most people either switch off before that point or become listeners for life.""",

    "/genre/news": """## News you can follow with your hands full

Radio is the quickest way to find out what is happening while you are doing something else. You can drive, cook or open the shop and still hear the headlines. The stations on this page are news and talk channels from many countries, live.

Most of them work to a clock. The main bulletin comes at the top of the hour, with a shorter one at half past. Between them you get interviews, phone-ins, business and weather. If you have only five minutes, join just before the hour.

## Pakistani and Urdu news

Radio Pakistan has read the news since the first day of the country in August 1947, and its bulletins are still the plainest around. Its city channels mix news with music, so look for the ones with "news" in the name if you want bulletins only.

Many Urdu listeners also follow international services. These are useful when you want to hear how a story from home looks from outside.

## World news in English

The BBC World Service is the one most people know. It covers Africa and Asia better than most home channels, and it runs through the night. From the United States you can hear all-news city stations, public radio and the audio of the big television channels. Britain has several talk stations where callers argue with the host about the morning's story.

For the Middle East, try English channels from the region and compare them with a European one. The facts are often the same, but the order in which they are told is not.

## Hearing the same story twice

A good habit with big news is to listen to two stations from different countries. Early reports are often wrong in the details, mainly numbers and names. If both agree, you can be fairly sure. If they do not, wait an hour. Nothing is lost by being second.

## Elections, matches and storms

On an election night or during a storm, local radio beats everyone. A station from that city will know which roads are closed and which counts have come in. Search for the city or open the [country list](/radio-stations) and choose a local talk station.

For match days go to [sports and cricket radio](/genre/sports). To keep up with Pakistan as a whole, the [Pakistan radio page](/country/pakistan) has the FM stations as well.

## Practical notes

News stations use little data because speech does not need a high bitrate. An hour is usually less than 30 MB at 64 kbps. The sound keeps playing while you open other pages of Sur Music.

We do not write the news and we do not edit these stations. Each one is responsible for what it broadcasts.""",

    "/genre/sports": """## Following a match without a screen

Before there were highlights on a phone, people followed cricket with a small radio against the ear. It still works. A good commentator tells you where the fielders are standing, how the ball moved and what the captain is thinking. You see the match in your head, and your eyes are free for the road or for work.

This page brings together live sports stations: cricket, football, American sports and all-day sports talk.

## Cricket commentary on radio

Test cricket and radio were made for each other. There is time between balls, and the commentators fill it with stories. One-day and T20 matches are quicker and louder, and Urdu and Hindi commentary makes them louder still.

Now the honest part. Commentary rights belong to different broadcasters for every series. A station that carried the last Pakistan match may not have the next one. Some are allowed to broadcast only inside their own country, so the online stream plays music or a message during the game. This is a rule of the rights holder and no website can switch it off.

What you can do:

- Look at the station from the country that is hosting the series. It has the best chance of having the rights.
- Try the stream half an hour before the toss, not when the first ball is bowled.
- Keep a second station ready in your favourites.

During the PSL, the Asia Cup, the IPL and World Cups more stations take commentary, so the list becomes more useful.

## Football

In Britain, football phone-ins after the final whistle are a sport of their own. Spanish and Latin American stations have the fastest commentators in the world, and you do not need to understand a word to know that it was a goal. The big European leagues have the same rights limits as cricket, so live match audio is not always available abroad.

## American sports talk

Stations from the United States talk about the NFL, the NBA and baseball from morning until midnight. Most big cities have at least one channel that follows the local team. Even when the game itself is blocked, the show before and after it usually is not.

## Is the radio ahead of the television?

An online stream runs behind the live game, often by twenty seconds to a minute. If a friend at the ground sends you messages, you will know the wicket before you hear it. Turn the notifications off if you want the surprise.

For scores and team news in between, the [news stations](/genre/news) read sport at the end of their bulletins. Indian and Pakistani sport is also covered on the [Pakistan radio page](/country/pakistan).""",

    "/genre/health": """## Health radio, in plain language

Most of us first hear about a health problem from a relative or a video with loud music. Radio is calmer. On a health station a doctor or a nurse answers ordinary questions, and nobody is trying to frighten you into clicking something.

The stations on this page talk about food, sleep, exercise, pregnancy, mental health, ageing and long-term illness. Some are run by hospitals and universities, some by community groups. There are wellness stations too, which mix talk with quiet music.

## What you can really learn from it

Good programmes explain how something works, for example why blood pressure is taken twice, what a sugar test result means, or why a course of antibiotics should be finished as prescribed. They help you to ask a better question at your next appointment.

They also show you that other people have the same worry. Hearing a caller describe your own problem can be the push you need to see a doctor.

## What radio cannot do

A programme does not know your age, your medicines or your history. **Please do not start, stop or change a medicine because of something you heard here.** For chest pain, trouble with breathing, sudden weakness on one side, heavy bleeding or a child who will not wake properly, call your local emergency number.

Be careful with any station that sells the cure it is talking about. A miracle powder with a phone number is an advertisement, even when the person speaking wears a white coat.

## Topics listeners look for

- **Sleep.** Regular hours, less light in the evening, and a cooler room. If you want sound to fall asleep to, we have a page for [relaxing sounds](/genre/relax-sleep).
- **Diabetes and blood pressure.** Both are common in South Asian families. Look for programmes with a dietitian who talks about roti, rice and chai, and not only about salads.
- **Mental health.** Many people find it easier to listen than to talk at first. If you feel you might harm yourself, please contact a local helpline or someone close to you today.
- **Women's health.** Pregnancy, periods and menopause are discussed openly on many stations, often with a woman doctor taking the calls.
- **Fasting and illness.** Before Ramadan several stations invite doctors to talk about fasting with diabetes.

## Listening on a walk

A half-hour programme is about the length of a good walk. Put one on, go out, and you have done two useful things at once.

If you prefer to choose the exact subject, search for it in our [podcasts](/podcasts). For learning in general, see [education radio](/genre/education).""",

    "/genre/education": """## Learning by ear

Radio has been a classroom for almost as long as it has existed. In places where the school was far away, lessons came over the air. That idea is still alive. Universities, language schools and public broadcasters run stations that teach something every day, and you can listen to them here for free.

You will find lectures, science programmes, history, book readings, language lessons and student radio. Student stations are the lively ones. You may get a lecture on economics, then an hour of music chosen by someone on her first show.

## Languages are the best use of it

If you are learning English, or any other language, radio gives you what a textbook cannot: real speed. In the first week you will catch names and numbers. By the third you will notice phrases that keep returning. Do not stop to look up every word.

A simple routine that works:

1. Choose one station and stay with it. You get used to the voices.
2. Listen for fifteen minutes at the same time every day.
3. Write down two phrases, not twenty.
4. Repeat one sentence aloud, copying the melody and not only the words.

News stations are good for this because the same story is told several times a day. The [news page](/genre/news) has English, Urdu, Hindi and Arabic channels.

## For students

Do not try to memorise from the radio. Use it to understand. A talk on photosynthesis or on the partition of India makes the chapter easier when you open the book afterwards.

While you are writing or solving problems, speech gets in the way. Switch to music without words, for example the quiet stations on the [relax and sleep page](/genre/relax-sleep).

## For parents and teachers

Audio is easier on young eyes than one more hour of screen. Play a ten minute story in the car and ask one question about it afterwards. In class, a short news bulletin is a good start to a discussion. We have a [page for children](/genre/kids) with stations made for them.

## For everyone else

Many people learn best after they have left school, when nobody is giving marks. Pick a subject you know nothing about. Listen to a talk on old maps, bees or bridges. You will be surprised how much stays with you when there is no exam at the end.

## Radio or a course?

A live station follows its own schedule, so you may join in the middle of a subject. If you want lesson one, then lesson two, use [podcasts](/podcasts). Many teachers and universities publish complete courses there, and you can go back to the part you missed.""",

    "/genre/kids": """## Radio made for children

There is plenty for children to watch and not much for them to simply listen to. The stations on this page play songs, stories, rhymes and gentle talk for young listeners. No pictures, no autoplay, no endless scrolling.

Some are run by public broadcasters. Others are small family stations. You will hear nursery rhymes, songs from cartoons and films, bedtime stories and programmes where children ring in.

## What to play and when

**In the morning.** Something bright with a beat helps shoes find feet. Songs with actions work best for the under-fives.

**In the car.** Stories beat songs on a long drive. Children who say they are bored will usually go quiet by the second minute of a good one.

**While drawing or playing.** Leave it on low. Children pick up new words from the background without anyone teaching them.

**At bedtime.** Choose a slow station and set the timer in the player for 15 or 30 minutes, so it stops by itself. For babies, rain and soft piano on the [relax and sleep page](/genre/relax-sleep) are often better than songs.

## Languages at home

If your family speaks one language at home and another outside, radio is a cheap and patient teacher. A child in Birmingham or Toronto who hears Urdu, Punjabi or Hindi songs every day keeps the sound of the language, even when he answers in English. Try the [Pakistani](/lollywood), [Hindi](/bollywood) and [Punjabi](/genre/punjabi) pages for songs the grandparents will know as well.

## A word to parents

These are live stations run by other people. We choose them by their labels and we cannot check every minute. Listen to a new station yourself for a while before you leave a child alone with it. Family stations can carry advertisements, and a few play ordinary pop in the evening.

Keep the volume low, above all with headphones. If you can hear the music from your child's headphones while standing next to them, it is too loud.

## Stories they can choose

Radio decides what comes next. When your child asks for the same story for the ninth time, use [podcasts](/podcasts) instead. Search for "kids stories" or "bedtime stories" and pick an episode. Older children often enjoy science and history shows made for them, and those are good on the way to school.

Teachers will find more on the [education page](/genre/education).

## No account needed

You do not have to sign up or give a child's name or age. Open the page, press play and put the phone on the shelf.""",

    "/podcasts": """## Radio you can start from the beginning

Radio is live, so you join wherever it happens to be. A podcast waits for you. You choose the episode, pause it when the doorbell rings and come back tomorrow.

On Sur Music you can play podcasts in the same player as the radio, without another app and without signing up. Search for a show, a subject or a person at the top of this page, or open one of the categories.

## If you have never listened to one

Start with something you already care about. A cricket fan should begin with cricket, not with a famous show about American politics that everyone recommends. Try three episodes before you decide. The first episode of most podcasts is the weakest, because the hosts were still learning.

Twenty to forty minutes is a comfortable length. It fits a commute, the washing up or a walk.

## What people listen to here

**Islamic lectures and recitation.** Complete series by one scholar, which you can follow in order. For live stations see [Islamic radio](/genre/islamic).

**News and current affairs.** A daily episode in the morning gives you the background that a bulletin leaves out. For the latest headlines, [live news radio](/genre/news) is quicker.

**Health.** Doctors explaining one subject at a time. It is information and not a replacement for your own doctor. We also have [health radio](/genre/health).

**Learning.** Languages, history, science, business. Many university lectures are free.

**Stories and crime.** The kind you keep listening to in the parked car.

**Urdu, Hindi and Punjabi shows.** Interviews, poetry, comedy and storytelling.

**For children.** Bedtime stories and science for curious ones. See also [kids radio](/genre/kids).

## How to find a good one

Look at the date of the newest episode. If it is two years old, the show has ended, which is fine for history and useless for news. Read the notes of one episode to see whether the subject is really discussed or only mentioned in the title. Then listen to five minutes from the middle, not the start. The middle tells you how the hosts really talk.

## Data and sound

Speech needs little data. One hour is usually between 30 and 60 MB, depending on the show. If you have limited internet, play on Wi-Fi.

## Who makes them

The shows belong to the people who make them. We use a public podcast directory to help you find them and we play the audio from the podcaster's own address. If you like a show, tell the person who makes it. Small shows live on that.""",

    "/genre/music": """## One page for people who just want music

Sometimes you do not want to think about a genre. You want something to play. This page mixes stations from many kinds of music, with South Asian music at the top and pop, rock and the rest below it. Press play on any of them.

If you know what you are in the mood for, these pages are quicker:

- [Bollywood and Hindi songs](/bollywood), new and old
- [Pakistani and Urdu songs](/lollywood)
- [Punjabi songs and bhangra](/genre/punjabi)
- [Ghazal](/genre/ghazal) for a quiet evening
- [Qawwali](/genre/qawwali) when you have an hour
- [English hits](/hollywood)
- [Relax and sleep sounds](/genre/relax-sleep)

## Why radio, when every song is on the phone?

Because choosing is work. After a long day, scrolling through a library of a hundred million songs is no rest at all. On radio someone has already chosen, and if you do not like it you change the station.

You also hear what you would never have searched for. Playlists are built from what you played last week. A presenter in Karachi or Lisbon does not know what you played last week, and that is the charm of it.

## Match the station to the moment

**Working or studying.** Music without words is easier. Try lo-fi, classical or ambient.

**Cooking.** Old film songs. No other music goes so well with onions.

**Cleaning the house.** Bhangra or dance, a little louder than usual.

**Guests.** Ghazal or soft instrumental music, low enough that nobody raises their voice.

**Driving at night.** A station with a talking presenter keeps you more awake than smooth music.

## Sound quality

You will see a number next to many stations, for example 128 kbps. Higher is better, but only up to a point. On phone speakers you will not notice much above 128. On good headphones or a home system, look for 192 or 320. If the sound keeps stopping, go the other way and pick a lower number.

An hour at 128 kbps uses about 58 MB of data. At 64 kbps it is about half.

## Keep the ones you like

Press the heart on a station to save it. Next time it is waiting in your favourites. The music goes on while you look at other pages, and the timer can switch it off when you fall asleep.

If you have your own songs on your phone or computer, our [music player](/my-music) plays them too. The files stay on your device.""",

    "/bollywood": """## Hindi songs, all day

For many of us film songs mark the years. One was playing at a cousin's wedding, another in the taxi on the way to a first job. The stations on this page play them all day long, from black and white classics to last Friday's release.

They come from India and from cities where Indians have settled: Dubai, London, Toronto, New Jersey, Sydney, Fiji. A station from Dubai sounds different from one in Mumbai. It has more talk about traffic on Sheikh Zayed Road and a softer mix of songs.

## Choose your decade

**The 1950s and 60s.** Lata Mangeshkar, Mohammed Rafi, Mukesh, Geeta Dutt. Tunes by Naushad, S. D. Burman and Shankar-Jaikishan. Look for stations with "old", "retro" or "golden" in the name.

**The 1970s and 80s.** Kishore Kumar and Asha Bhosle with R. D. Burman's bass lines, then the disco years.

**The 1990s.** Kumar Sanu, Udit Narayan, Alka Yagnik. If you grew up with cassettes, this is your period, and a surprising number of stations play nothing else.

**From 2000 until now.** A. R. Rahman changed the sound of film music. After him came Pritam, Vishal-Shekhar and Shankar-Ehsaan-Loy, and the voices of Shreya Ghoshal, Sonu Nigam and Arijit Singh.

## Vividh Bharati and the presenters

Before private FM there was Vividh Bharati, the entertainment service of All India Radio, on air since 1957. Generations wrote postcards to it to ask for a song and to hear their name read out. The request programme never died. On many of today's stations you can send a message and wait for your turn, just like your parents did with a postcard.

## Listening from abroad

If you live far from India, a station from home gives you more than songs. You hear the advertisements, the festival greetings, the weather and the jokes. During Diwali, Holi and Eid the programmes change completely.

Mind the clock. Evening shows in Mumbai reach London in the afternoon and New York in the morning.

## When a station will not play

Some Indian stations limit their online stream to India, or change the address without telling anyone. If you press play and nothing happens, try the next one. We remove stations that stay silent.

## Close neighbours

Many songs you love have a cousin across the border. The [Pakistani music page](/lollywood) has film songs, Coke Studio and pop. For slower evenings there is [ghazal](/genre/ghazal), and for weddings [Punjabi radio](/genre/punjabi). English songs are on the [English hits page](/hollywood).""",

    "/lollywood": """## Songs from Pakistan

Pakistani music does not fit in one drawer. A single evening of radio can take you from a Madam Noor Jehan film song to a Junoon guitar solo, then to a folk singer from Tharparkar and a Coke Studio duet. The stations on this page play all of it, mostly in Urdu, with Punjabi, Sindhi, Pashto and Saraiki songs in between.

## The film years

In the 1960s and 70s the studios of Lahore and Karachi were busy, and the songs from those films have outlived the films. Noor Jehan sang many of them. Ahmed Rushdi gave the country "Ko Ko Korina", often called its first pop song. Mehdi Hassan sang for the screen before the world knew him for ghazals, and Runa Laila and Nahid Akhtar were on every radio.

Stations play these mostly late at night and on Sunday mornings.

## Pop, rock and after

Nazia and Zoheb Hassan brought disco to Pakistani living rooms in the early 1980s. Vital Signs followed, with "Dil Dil Pakistan" in 1987, and then Junoon, Strings, Hadiqa Kiani, Abrar-ul-Haq and Ali Zafar.

Coke Studio began in 2008 and did something nobody expected. It made teenagers listen to folk and qawwali. "Pasoori" by Ali Sethi and Shae Gill came out of it in 2022 and went around the world.

Today you will hear Atif Aslam, Hasan Raheem, Asim Azhar and a long line of new names who started in their bedrooms.

## FM in Pakistan

Private FM came to the big cities in the middle of the 1990s, and driving has not been the same since. The presenters matter as much as the songs. People phone in to dedicate a song, ask for a prayer or complain about the electricity.

If you want a particular city or a frequency you know from home, open the [Pakistan radio page](/country/pakistan). It lists stations from Karachi, Lahore, Islamabad, Peshawar, Quetta and smaller towns.

## For Pakistanis abroad

A cab in Dubai, a night shift in Manchester, a kitchen in Houston: this is where much of the listening happens. Put on a station from your own city and you get the azan at the right time for your mother, the traffic you no longer sit in, and the price of tomatoes.

Pakistan is five hours ahead of London in winter and four in summer. From New York it is ten hours in winter and nine in summer. The morning shows in Lahore are your late evening in America.

## More to explore

[Ghazal](/genre/ghazal) and [qawwali](/genre/qawwali) have their own pages. For [naat](/genre/naat) and recitation see [Quran radio](/genre/quran). For songs from the other side of the border there is [Bollywood radio](/bollywood).""",

    "/hollywood": """## English songs from everywhere

This page is for English-language music: the current chart, the songs of last summer, and the ones you still know every word of from school. The stations come mainly from the United States and Britain, with good ones from Canada, Australia, Ireland and the Gulf.

## Which kind of station is it?

Radio people have their own names for formats. Knowing a few saves time.

**Top 40 or CHR** plays the biggest songs of the week, again and again. If you want to know what is popular, this is the place, for about an hour.

**Hot AC** mixes new songs with hits from the last twenty years. It is the safest choice for an office.

**Classic hits** means the 70s, 80s and 90s. The songs are familiar, and the presenters often remember when they were new.

**Rock** stations split into classic, alternative and hard. The name normally says which.

**R&B and hip-hop** stations are strongest in American cities. In the evening they slow down.

**Country** has become the biggest format in much of America. Three minutes, one story, and usually a truck.

## Local radio has a flavour

A station in Nashville does not sound like one in Manchester. If a station only plays songs, you could be listening to any playlist. Look for one with live presenters and local news. You will learn about a school fair in Ohio or a bus strike in Leeds, and for a moment you are there.

## Good for your English

Songs are a pleasant way to learn. Pick a singer who pronounces clearly. Listen first, read the words later. The talk between songs is even better practice, because it is the way people really speak. If you want more talk and less music, the [news stations](/genre/news) are helpful, and we have tips on the [education page](/genre/education).

## Clean versions and family listening

Daytime radio in Britain and America plays edited versions of songs with strong language. Online-only stations do not always do this. For children, use the [kids page](/genre/kids).

## When you are tired of the chart

Everyone gets there. Change the decade before you change the genre. Ten minutes of 1985 can make this week's number one bearable again. Or leave English for a while. The [Bollywood](/bollywood), [Pakistani](/lollywood) and [Punjabi](/genre/punjabi) pages are one click away, and you do not need to understand the words to enjoy them.

For music to work or sleep with, try [relaxing sounds](/genre/relax-sleep). For a mix of everything, open the [music page](/genre/music).""",

    "/genre/punjabi": """## Loud, warm and hard to sit still to

Punjabi music has a reputation for weddings, and it has earned it. But there is far more to it than the dhol. The same language gave us the love stories of Heer and Mirza, the verses of Bulleh Shah, and songs that women sang together long before anyone recorded them.

The stations on this page come from Punjab on both sides of the border, and from places where Punjabis have made a home: Vancouver, Toronto, Birmingham, Southall, California, Melbourne.

## What you will hear

**Bhangra** began as a harvest dance. In the 1980s bands in Britain added drum machines and keyboards, and that sound came back to India and changed its pop music.

**Folk.** Alam Lohar with his chimta, Surinder Kaur, Asa Singh Mastana, Kuldeep Manak. Listen for tappe and mahiye, short verses that say a lot in two lines.

**Sufi poetry.** Bulleh Shah, Waris Shah, Baba Farid and Mian Muhammad Bakhsh are sung in every style, from a single voice to a full band.

**Today's Punjabi pop and hip-hop.** Diljit Dosanjh, AP Dhillon, Karan Aujla and the late Sidhu Moose Wala took Punjabi to charts and stadiums where nobody expected it.

## Two scripts, one song

In India Punjabi is written in Gurmukhi and in Pakistan in Shahmukhi, so many people cannot read each other's books. On the radio that wall disappears. A joke told in Lahore is understood in Ludhiana, and the callers prove it every day.

## Radio abroad

Punjabi radio outside Punjab is more than music. In Canada and Britain the morning programmes discuss immigration rules, truck routes, school admissions and council elections, and elders phone in with opinions about all of them. For newcomers it is practical help in their own language.

Some of these stations carry Gurbani early in the morning, and others play naat and qawwali on Fridays. Look at the station name, or just try it at different hours.

## Weddings and parties

If you need music for a mehndi or a party and there is no DJ, a bhangra station can carry the evening. Test it a day earlier at the same hour, because many stations switch to talk or slow songs at night. Keep a second one ready in your favourites. Connect the phone to power and switch off notifications, or everyone will hear your messages.

## Nearby pages

Hindi film songs with a Punjabi heart are on the [Bollywood page](/bollywood). For Pakistani music see [Lollywood](/lollywood). Bulleh Shah in long form is waiting on the [qawwali page](/genre/qawwali).""",

    "/genre/ghazal": """## Music for when the house is quiet

A ghazal is a poem first and a song second. It is made of couplets, called sher, and each one stands on its own. You can lose the thread, make tea, come back and be moved by the next two lines. This makes it perfect for radio late in the evening.

## How a ghazal works

The first couplet, the matla, sets the rhyme and the refrain. After that the refrain comes back at the end of every second line, and half the pleasure is guessing how the poet will reach it this time. In the last couplet, the maqta, poets often put their own name.

You do not need to know any of this to enjoy one. But once you notice the refrain, you will start listening like an old hand.

## Poets behind the songs

Mirza Ghalib is quoted more than anyone, and understood less than people admit. Mir Taqi Mir came before him and wrote more simply. Among the moderns, Faiz Ahmed Faiz put prison, politics and love into the same line, and Ahmad Faraz and Parveen Shakir are the ones young people send each other.

## Singers

**Mehdi Hassan** sang Faiz's "Gulon Mein Rang Bhare" so well that the poet is said to have called it his. He takes a line slowly and turns it to every side.

**Begum Akhtar** came from the older world of the salons, with a slight break in her voice that no one has managed to copy.

**Ghulam Ali** plays with the rhythm. "Chupke Chupke Raat Din" is the one everybody knows.

**Jagjit Singh** brought guitar and simpler words, and with them millions of listeners who thought ghazal was difficult. He often sang with his wife, Chitra.

**Iqbal Bano, Farida Khanum and Abida Parveen** deserve an evening each. Start with Farida Khanum's "Aaj Jaane Ki Zid Na Karo".

## If the Urdu is difficult

Do not worry about the Persian words at first. Take one couplet you liked, look it up later and read what it means. After ten or fifteen you will find the same words returning: *gham* for sorrow, *yaar* for friend or beloved, *hijr* for separation, *shab* for night.

## Finding it on radio

Only a few stations play ghazal all day, and our list shows those that are working now. Many Indian and Pakistani stations keep an hour for it after ten at night. Try the [Pakistani](/lollywood) and [Hindi](/bollywood) pages at that time.

If you want the same poetry with more fire, go to [qawwali](/genre/qawwali). If you want only quiet, and no words at all, try [relaxing sounds](/genre/relax-sleep).""",

    "/country/pakistan": """## Pakistani radio, live from your browser

This page has the stations of Pakistan in one place: music, news, talk, religious and regional channels. Press play and listen. There is nothing to install, and it works the same in Lahore, London or Riyadh.

## City by city

**Karachi** has the busiest FM dial in the country, with music, traffic and phone-ins from early morning. **Lahore** mixes film songs, Punjabi programmes and a lot of chatter. **Islamabad and Rawalpindi** share their stations, with more English in between.

**Peshawar** is the place for Pashto music and talk. **Quetta** adds Balochi, Brahui and Hazaragi programmes. In **Hyderabad** and the towns of Sindh you hear Sindhi songs and kafi. **Multan** and southern Punjab bring Saraiki, and **Faisalabad**, **Sialkot** and **Gujranwala** have their own local channels.

Use the region buttons above the list to see only one part of the country.

## Finding a station by its number

At home we remember stations by frequency. FM 100, FM 101, FM 89. The number tells you where to turn the dial in one city, but it can be a different station in the next. Online it is simpler to search by name. If you only remember the number, type it in the search box together with the city.

## Radio Pakistan

The national broadcaster has been on air since independence in 1947. Besides its news it has regional stations in many languages, and an archive of plays and music that older listeners still speak about. Its FM 101 network plays music in the cities.

## Cricket days

When Pakistan plays, half the country listens. Commentary in Urdu is carried by different stations from series to series, because the rights change. The [sports page](/genre/sports) explains how to find it.

## Listening from abroad

If you are one of the millions of Pakistanis who live outside the country, a home station fits into your day better than a video call. Let it play while you cook. You will catch the azan, the weather, the wedding season and the arguments about load-shedding.

Pakistan Standard Time is UTC+5 all year. It is one hour ahead of Dubai and two ahead of Riyadh.

## Why some stations are missing

We list only stations that send a secure stream which plays in a browser. Some FM channels have no online stream, and others switch theirs off for months. If you run a Pakistani station, or you know one that should be here, please [write to us](/contact). It costs nothing to be listed.

## By what they play

[Urdu and Pakistani songs](/lollywood), [naat](/genre/naat), [Quran](/genre/quran), [qawwali](/genre/qawwali), [Punjabi](/genre/punjabi) and [news](/genre/news) have their own pages.""",
}
