"""Hand-written introductions for the most listened and best-known stations (Dec 2026, the owner's request).
Keyed by the station's uuid. Each text is written for that one station: what it is, what it plays and when to listen.
Only well-established facts; nothing generated from the directory. A station without an entry keeps the usual page."""

STATION_ABOUT = {
    # Pakistan
    "a754b1cb-4a13-47ab-9215-10473d5a13c8": (
        "Hum FM 106.2 is a Pakistani FM station from the Hum Network, the media group behind the Hum TV channel. "
        "It is an entertainment station first: Pakistani and Indian film songs, new Urdu pop, light chat between tracks "
        "and shows aimed at young listeners and families. It broadcasts in several big cities, and online it plays the "
        "same everywhere. It is a good choice when you want familiar songs with a friendly Pakistani voice in between, "
        "for example during a long drive or while working at home. Like most commercial stations, it carries adverts and "
        "short breaks, so if you prefer non-stop music, try a ghazal or old-songs station as well."),
    "755d2c71-1bdd-45b0-a526-02f0e4754af5": (
        "Radio Pakistan Islamabad is part of the Pakistan Broadcasting Corporation, the national public broadcaster, "
        "which has been on air since Pakistan's independence in 1947 and has its headquarters in Islamabad. The station "
        "carries news bulletins, current affairs, discussion programmes, religious broadcasts and music, mostly in Urdu. "
        "It is the place to hear the official national news and the sound of public radio in Pakistan. Listen at the "
        "top of the hour for bulletins, or in the evening for longer programmes. Times are in Pakistan Standard Time, "
        "five hours ahead of GMT."),
    "828fb723-869a-45bb-80b1-e295d2c7dd15": (
        "FM 101 Karachi is the Karachi service of FM 101, the FM channel of Radio Pakistan (the Pakistan Broadcasting "
        "Corporation). It mixes music with news, talk and programmes for the city, in Urdu and sometimes English. "
        "Because it is public radio, it has fewer adverts than many private stations and carries the national news on "
        "the hour. It is a good companion for Karachi's long commutes, and for Karachiites abroad who want to hear the "
        "city's voice. Other FM 101 cities have their own streams, so if you are from Lahore, Islamabad or Multan, look "
        "for your city's service too."),
    "34cdd9d2-fba9-4a1e-a0d0-35d70252d349": (
        "This is Radio Pakistan's Lahore service for news and current affairs, from the Pakistan Broadcasting "
        "Corporation. Expect bulletins, interviews, analysis of political and economic events, and programmes about "
        "life in Punjab, mostly in Urdu with some Punjabi. It is speech-heavy, so it is better for keeping up with the "
        "news than for background music. Lahore listeners abroad often use it to follow what is being discussed at home. "
        "Listen in the morning and evening for the main news hours, remembering that Pakistan Standard Time is five "
        "hours ahead of GMT."),
    # South Asian radio abroad
    "619478a1-fb89-4864-bf88-80e9ba7382ce": (
        "Radio Mirchi Dubai is the UAE service of Radio Mirchi, one of India's best-known private FM brands. It plays "
        "Bollywood hits, new Hindi songs and classics, with presenters who speak to the large South Asian community in "
        "the Emirates. Between songs you will hear local chat, contests and Gulf-time breakfast and drive shows. It is "
        "a cheerful choice if you live in the UAE, or if you simply want Hindi film music with a lively voice. The "
        "station carries adverts, like most commercial radio, and its schedule follows Gulf Standard Time, four hours "
        "ahead of GMT."),
    "79e04d78-8c37-4083-9c70-caa009f84217": (
        "Radio Mirchi Bay Area brings the Radio Mirchi brand to South Asian listeners in the San Francisco Bay Area in "
        "the United States. It plays Bollywood and Hindi music, from new releases to old favourites, with presenters "
        "and community announcements aimed at Indian-American families. It is popular with people who grew up with "
        "Hindi FM in India and want the same feel abroad. Its shows follow Pacific Time, so the morning show there is "
        "evening in India and late night in the Gulf. Expect adverts from local businesses between songs."),
    "b2bd5eb7-704e-492e-b0e6-c91e32998c7e": (
        "Lyca Radio 1458 AM is a London station for the British Asian community, broadcasting on medium wave and "
        "online. It plays Bollywood, Punjabi and Asian pop, with talk, phone-ins, community news and religious "
        "programmes. For many families in London it has been a familiar voice for years, and online it reaches "
        "listeners far beyond the city. It is a good choice if you want Asian music with a British accent and news "
        "about the community in the UK. Programmes follow UK time."),
    # Quran and reciters
    "0b14ae20-92b3-4db7-834f-ee6ba39ad080": (
        "This station plays the Quran recited by Sheikh Mishary Rashid Alafasy, the Kuwaiti imam and reciter whose "
        "clear, melodious voice is known in Muslim homes around the world. He is also known for his nasheeds and duas. "
        "The stream runs through the surahs continuously, so it suits morning recitation, study, travel or quiet time "
        "at home. Many listeners use it to learn correct pronunciation by listening along. If you would like the "
        "meaning as well, try the Quran translation channels on Sur Music, which recite and then translate."),
    "3f5d8a52-dea9-4201-9575-a58adc8e9263": (
        "This station is dedicated to Sheikh Mahmoud Khalil Al-Hussary (1917–1980), the Egyptian reciter famous for "
        "his precise, measured murattal style. His recordings are among the most widely used for learning tajweed, "
        "because every letter and rule is clear. Listening to this stream is like sitting with a careful teacher: it is "
        "calm and steady rather than dramatic. It is especially good for students memorising the Quran and for anyone "
        "who wants a slow, clear recitation in the background while reading or praying."),
    "0155ec12-7308-468a-88dc-fcbd440e01da": (
        "This station plays recitations by Sheikh Mustafa Ismail (1905–1978), one of the great Egyptian reciters of "
        "the twentieth century, celebrated for his expressive mujawwad style. His recitations move between the "
        "maqamat (melodic modes) with great skill, and many were recorded live, so you can hear the audience's "
        "response. It is a stream for listening with attention, perhaps in the evening or on a Friday. If you prefer a "
        "slower teaching style, Sheikh Al-Hussary's station is a good companion."),
    "5e1c31e7-7541-439a-9081-6f78508bb637": (
        "This station plays the Quran recited by Sheikh Yasser Al-Dosari, the Saudi reciter known for his moving voice "
        "and for leading prayers at the Masjid al-Haram in Makkah. His recitation is emotional yet clear, and it is "
        "especially loved during Ramadan and in the night prayers. The stream runs continuously, so you can leave it "
        "on while you read, rest or prepare for prayer. For variety, Sur Music also has stations for Sheikh Alafasy, "
        "Sheikh Al-Hussary and many other reciters."),
    "13a37b90-41f5-4b3e-9789-3e3a80fa2e45": (
        "This is a stream of Egypt's Holy Quran Radio from Cairo, a station founded in the 1960s that has broadcast "
        "recitation and religious programmes for decades. Its schedule features the great Egyptian reciters, "
        "including Al-Hussary, Abdul Basit, Al-Minshawi and Mustafa Ismail, along with tafsir and lessons in Arabic. "
        "For many Muslims in Egypt and beyond, it is the sound of home and of the old radio sets of their parents. "
        "Programmes follow Cairo time."),
    # United Kingdom
    "598c4d0e-6b06-43fb-bff4-717c591213a9": (
        "BBC World Service is the BBC's international radio service, broadcasting news and current affairs in English "
        "from London to listeners around the world. It began in the 1930s and is known for its global network of "
        "correspondents, regular news bulletins and documentaries on science, health, culture and business. It is a "
        "good station for following world events, and many people also use it to improve their English, because the "
        "presenters speak clearly. The BBC also runs services in many other languages; this stream is the English one."),
    "4ad5bdc7-01e5-47c9-a1f9-751671b4707e": (
        "Capital is one of the UK's biggest hit-music stations, run by the Global media group. It plays the latest pop, "
        "dance and hip-hop hits, with well-known presenters, a lively breakfast show and chart countdowns. If you want "
        "to hear what young people in Britain are listening to right now, this is a good place to start. Expect "
        "adverts, celebrity chat and competitions between songs. Programmes follow UK time, so the breakfast show "
        "starts early in the morning London time."),
    "c4077677-dc2f-11e9-a8ba-52543be04c81": (
        "Heart 80s is a decade station from the Heart network in the UK that plays only hits from the 1980s: synth-pop, "
        "power ballads, new wave and the big dance songs of the decade. It is upbeat, familiar music for a drive, a "
        "workout or a kitchen dance. Presenters keep the talk short, and the playlist leans towards songs most people "
        "can sing along to. If you love the 90s too, Heart also has a 90s station on Sur Music."),
    "52bb00fe-dc31-11e9-a8ba-52543be04c81": (
        "Heart 90s plays hits from the 1990s, from Britpop and boy bands to R&B and dance anthems. It is part of the "
        "Heart network in the UK and is aimed at listeners who grew up with that music. The tone is relaxed and "
        "nostalgic, with plenty of songs you will recognise in the first few seconds. It is good background music for "
        "work or a long journey. For the decade before, try Heart 80s."),
    "0a1e0bb0-dc37-11e9-a8ba-52543be04c81": (
        "Gold is a UK oldies station from the Global group that plays classic hits, mostly from the 1960s, 1970s and "
        "1980s: soul, Motown, classic pop and rock. It is gentle, familiar music with short links from presenters. "
        "Many older listeners enjoy it because it plays the songs they grew up with, and younger listeners discover "
        "the classics their parents loved. It works well as background music for a long afternoon."),
    "9f5d0645-ae1e-4e9f-9b2f-91fa63d5b1fa": (
        "talkSPORT is a British sports radio station that mixes live commentary, phone-ins, interviews and lively "
        "debate, mostly about football but also boxing, cricket and other sports. It is opinionated and fast-moving, "
        "good company for fans who like strong views. Note that live match commentary depends on broadcasting rights, "
        "and some commentary may not play outside the UK. Between matches, the talk shows keep the conversation going "
        "all day."),
    # Germany and Austria
    "240d28b9-7858-48d2-a816-9cf8e1875fe8": (
        "SWR3 is the pop station of Südwestrundfunk, the public broadcaster for the German states of Baden-Württemberg "
        "and Rhineland-Palatinate. It plays current hits and well-known pop and rock, with news, traffic, comedy and "
        "presenters who talk in a relaxed, humorous way. It is one of Germany's most popular stations and a good "
        "choice for listeners learning German, because the language is everyday and lively. Programmes follow Central "
        "European Time."),
    "1c3e8be2-5b14-4933-bad3-87cbc227cba4": (
        "Deutschlandfunk is Germany's national public radio station for news and information, based in Cologne. Its "
        "programmes include detailed news bulletins, interviews, background reports, science, culture and political "
        "debate, in clear standard German. It has very little music compared with pop stations, which makes it ideal "
        "for people who want serious news, and for advanced learners of German. Listen on the hour for the news, or in "
        "the morning for its well-known information programme."),
    "10f16cf6-bc45-4b67-8f17-9758f249a61a": (
        "Deutschlandfunk Kultur is the culture station of Germany's national public broadcaster, based in Berlin. It "
        "covers literature, theatre, art, philosophy, radio plays and classical, jazz and world music, along with news. "
        "It suits listeners who enjoy thoughtful conversation and long features. For hard news and politics, its sister "
        "station Deutschlandfunk is the better choice."),
    "0de82079-04e7-407b-b616-e0726eba5244": (
        "Bayern 3 is the pop station of Bayerischer Rundfunk, the public broadcaster for Bavaria in southern Germany. "
        "It plays current hits and popular songs, with regular news, traffic reports for Bavaria's roads and friendly "
        "presenters. It is one of the most listened-to stations in the region. If you know Munich or Bavaria, this is "
        "a quick way to feel close to it. For news only, Bayerischer Rundfunk also runs BR24."),
    "787eda99-1532-4ee0-b14e-fdb88ec71530": (
        "BR24 is the news station of Bayerischer Rundfunk, the public broadcaster for Bavaria. It runs news around the "
        "clock, with frequent bulletins, weather, traffic and reports from across Bavaria, Germany and the world. It is "
        "speech-based and repeats the main stories through the hour, which makes it useful for a quick update and for "
        "learners of German who want to hear the same news more than once."),
    "e723f7f8-0db1-4bc5-a64c-64d8377f9f9a": (
        "Hitradio Ö3 is the pop station of ORF, Austria's public broadcaster, and one of the most popular stations in "
        "the country. It plays current hits and pop classics, with news, traffic, comedy and well-known Austrian "
        "presenters. The breakfast show is especially popular. It is a good way to hear everyday Austrian German and "
        "what Austrians are listening to today."),
    "1e13ed4e-daa9-4728-8550-e08d89c1c8e7": (
        "FM4 is ORF's alternative youth station in Austria, known for indie, electronic, hip-hop and new music that you "
        "rarely hear on mainstream radio. Unusually, many of its programmes are presented in English, alongside German, "
        "so it is popular with international listeners and language learners. It also covers film, games, culture and "
        "social issues. If you like discovering new bands, FM4 is a great place to start."),
    # France
    "d39ab442-6c34-4097-afd0-e298ac21e50c": (
        "Nostalgie is a French music station that plays classic hits, mainly from the 1960s to the 1980s, with French "
        "chanson and international pop side by side. It is gentle, familiar music for an afternoon or a long journey, "
        "and a nice way to discover the great French singers of the past. Presenters speak French, so it is also "
        "pleasant listening practice for learners."),
    "36eba167-5c51-4421-98f0-d2cda24be928": (
        "NRJ Hits is a music stream from NRJ, one of France's biggest radio brands, playing current hits with little "
        "talk. Expect the songs topping the charts in France and internationally, from pop to dance and urban music. "
        "It is good energy for a workout or a party. For a softer sound, try Chérie FM, and for older hits, Nostalgie."),
    "f9ed1fa4-63d7-45a4-bdd6-48c5567f0f6b": (
        "Chérie FM is a French station that plays soft pop and love songs, French and international, from recent hits "
        "to well-loved classics. Its calm, romantic mood makes it popular as background music at work or at home in the "
        "evening. The presenters speak French, and the songs are easy to follow, which makes it pleasant for learners "
        "too."),
    "12e68964-5928-4623-b82e-4bf9a4963780": (
        "RMC is a French talk station known for news, debate and sport. Its programmes mix interviews, listener "
        "phone-ins and strong opinions, and it carries a lot of sports talk, especially football. It is fast, "
        "conversational French, good for advanced learners who want to hear how people really speak. Live sports "
        "commentary may depend on broadcasting rights."),
    # United States
    "510aeeac-e7a0-41c2-aea2-e572e811ffe7": (
        "Fox News Radio is the radio service of Fox News in the United States. It carries hourly news updates, "
        "interviews and talk about politics, business and current events, from a perspective that many listeners "
        "describe as conservative. If you want a full picture of American news, it is worth comparing it with other "
        "networks, such as MSNBC and public radio stations, which take different approaches."),
    "0b2c57db-885d-46d8-bbee-0651449759f1": (
        "This is the audio of MSNBC, the American cable news channel. It carries political news, interviews and "
        "commentary, with a perspective that many listeners describe as liberal. Because it is a television channel, "
        "some segments refer to pictures you cannot see, but most of the discussion works well as radio. For a "
        "balanced view of American politics, compare it with other networks and with public radio news."),
    "42c0308b-908d-4243-92e5-05d658ecb781": (
        "KEXP is a listener-supported, non-commercial radio station from Seattle in the United States, loved by music "
        "fans around the world. Its DJs choose the music themselves, so you will hear independent rock, hip-hop, "
        "electronic, world music and new bands you may never have heard before. KEXP is also famous for its live "
        "studio sessions with artists from many countries. If you enjoy discovering music, this is one of the best "
        "stations anywhere."),
    "960cf833-0601-11e8-ae97-52543be04c81": (
        "Groove Salad is the most popular channel of SomaFM, a listener-supported internet radio station from San "
        "Francisco that has been running since 2000. It plays ambient, downtempo and chill electronic music with no "
        "adverts and very little talk. It is a favourite for studying, working and relaxing, because the music flows "
        "smoothly without sudden changes. SomaFM has many other channels, each with its own mood."),
    "960c7c81-0601-11e8-ae97-52543be04c81": (
        "Secret Agent is a SomaFM channel inspired by spy films and 1960s lounge music: cool jazz, retro grooves and "
        "cinematic soundtracks. SomaFM is a listener-supported internet station from San Francisco, without adverts. "
        "Secret Agent is a fun, stylish background for work, a dinner party or a late evening. If you like calmer "
        "electronic music, try SomaFM's Groove Salad."),
    "9fe19f6a-6e9c-4c58-bdf1-4d8431934d09": (
        "Radio Paradise is a listener-supported internet radio station from California, run without adverts by human "
        "DJs who mix rock, indie, world, electronic, jazz and classical music in surprising ways. This Main Mix stream "
        "is in FLAC, a lossless format, so it sounds excellent on good speakers or headphones, but it uses much more "
        "data than a normal stream. On mobile data, choose one of the lower-bitrate Radio Paradise streams instead."),
    # Switzerland, Spain, Italy
    "766a0b33-3936-458b-ab92-db8500dccaf9": (
        "Radio Swiss Jazz is a jazz station from SRG SSR, the Swiss public broadcaster. It plays jazz, blues and soul "
        "around the clock, with no adverts and almost no talk. The selection leans towards smooth, melodic jazz, which "
        "makes it a favourite for working, reading and dinner. If you want to explore jazz without searching for "
        "albums, this is an easy place to start."),
    "00526b4f-47a3-432d-baca-f914c1273f0b": (
        "COPE is a major Spanish radio network that broadcasts news, talk and sport, and this is its Madrid service. "
        "Expect morning news shows, political discussion, interviews and lively sports coverage, especially football. "
        "It is fast, natural Spanish, good for advanced learners. Live football commentary depends on broadcasting "
        "rights and may not be available everywhere."),
    "de39fc19-0636-4d05-acbb-2aba2c0d1f7a": (
        "LOS40 Classic is a Spanish music station from the LOS40 family that plays hits from the 1980s, 1990s and "
        "2000s, both Spanish and international. It is upbeat and nostalgic, ideal for a drive or a workout. If you are "
        "learning Spanish, the Spanish-language songs and short presenter links make it easy listening practice."),
    "5d6b5573-d661-477a-82fc-1d0d03799679": (
        "Radio 5 Todo Noticias is the all-news station of Radio Nacional de España, Spain's public radio broadcaster. "
        "It carries short news bulletins, reports and features throughout the day, repeated and updated regularly. It "
        "is clear, standard Spanish, which makes it very useful for learners who want to hear the same stories several "
        "times, and for anyone who wants a quick update on Spanish news."),
    "30494962-3178-42e2-9b3e-60aa397f83d9": (
        "This stream comes from Rai, Italy's public broadcaster, and is dedicated to sport. It carries sports news, "
        "discussion and, depending on rights, live coverage of events such as football, cycling and motor racing. It is "
        "a good way for Italian sports fans abroad to keep up. Some live events may not be available outside Italy."),
    # Turkey, Middle East, Africa, Europe, Asia
    "2a372113-4b74-41aa-a1e8-3dcb5d66de61": (
        "JOY Türk is a Turkish station that plays slow and romantic Turkish pop, from current songs to much-loved "
        "classics. Its calm, emotional mood makes it popular in the evening and as background music at work. It is a "
        "good introduction to Turkish pop for new listeners, and a comforting sound for Turks living abroad."),
    "1ca0c477-cdb5-4e7e-a6b2-db854e6b311d": (
        "Damar Türk FM plays damar and arabesk music, the deeply emotional Turkish songs about love, loss and longing. "
        "These songs are hugely popular in Turkey, especially late at night and on long drives. If you enjoy heartfelt "
        "singing, this is the station to try. For softer Turkish pop, JOY Türk is a gentler choice."),
    "047fcfb5-9e59-478e-9e6a-a006cc401868": (
        "Nogoum FM is an Egyptian music station from Cairo that plays Arabic pop, from the latest Egyptian and Gulf "
        "hits to well-known classics. It is lively, with presenters who chat in Egyptian Arabic between songs. It is a "
        "great way to hear what is popular in Egypt today, and for learners, a chance to get used to the Egyptian "
        "dialect."),
    "ac15c045-6f16-4021-b35c-00b265b7201d": (
        "Kameme FM is a Kenyan radio station that broadcasts in the Kikuyu language, one of the most widely spoken "
        "languages in Kenya. It carries music, news, talk shows and programmes for the Kikuyu community in Kenya and "
        "abroad. For Kenyans far from home, it is a familiar voice; for others, a window into Kenyan radio and music."),
    "d377fdb9-9136-47de-a1f4-6b02a1bc7f72": (
        "Radio 357 is a Polish internet radio station supported by its listeners, started in 2021 by a team of well-known "
        "Polish radio journalists. It mixes thoughtful conversation, news and a wide range of music, from rock and "
        "alternative to classics. It is popular with listeners who want intelligent radio without commercial pressure. "
        "Programmes are in Polish."),
    "835070cd-bf45-4e48-88a4-e9f9a0d7dd9e": (
        "CNR-1, the Voice of China, is the main news channel of China National Radio, the national radio broadcaster of "
        "China. It carries news bulletins, reports and current affairs programmes in Mandarin Chinese. It is the "
        "official voice of Chinese public radio and useful for advanced learners of Mandarin who want to hear "
        "standard, formal Chinese."),
    "37acc36e-e070-4225-9d9f-d3c3610470fd": (
        "Iran International is a Persian-language news broadcaster based in London. This stream carries its news "
        "coverage, interviews and discussion about Iran and the region, in Persian. It is one of several Persian news "
        "services available abroad. As with any news source, comparing it with other broadcasters gives a fuller "
        "picture."),
}

# A second paragraph for each station: when it is best heard, who it suits and where to go next on Sur Music.
STATION_ABOUT_MORE = {
    "a754b1cb-4a13-47ab-9215-10473d5a13c8": "Hum FM is at its liveliest in the morning and evening drive hours in Pakistan, when presenters take calls and play requests. For other Pakistani FM stations with a similar sound, look at FM 100, City FM 89 and Mast FM 103 on the Pakistan FM page.",
    "755d2c71-1bdd-45b0-a526-02f0e4754af5": "Because it is a public service, the station gives time to programmes you rarely hear on commercial radio: agriculture, education, talks by scholars and regional music. If you want Radio Pakistan from another city, the Pakistan radio page lists the Karachi, Lahore, Peshawar, Quetta and Multan services too.",
    "828fb723-869a-45bb-80b1-e295d2c7dd15": "Morning and evening hours carry the busiest mix of news and music. If you want a private Karachi station with more chat and city gossip, try Apna Karachi FM 107 or Hot FM 105 as well, and compare which one feels more like home.",
    "34cdd9d2-fba9-4a1e-a0d0-35d70252d349": "If you want music from Lahore rather than talk, pair this stream with a Punjabi or ghazal station. The Lahore radio page on Sur Music collects the city's stations, so you can switch between news and music in one place.",
    "619478a1-fb89-4864-bf88-80e9ba7382ce": "Morning and evening drive-time shows are the busiest, as many listeners tune in on their way to and from work. If you live in the Gulf and want other Hindi, Urdu or Malayalam stations, the UAE radio page lists them together.",
    "79e04d78-8c37-4083-9c70-caa009f84217": "Weekend shows often feature community events, festivals and local business news for the Bay Area. If you are elsewhere in North America, the USA and Canada pages on Sur Music list other Hindi, Punjabi and Urdu stations.",
    "b2bd5eb7-704e-492e-b0e6-c91e32998c7e": "Medium wave can sound crackly in a car, but the online stream is clear. If you want more British Asian radio, the UK radio page and the Punjabi radio page list other stations from London, Birmingham and Leicester.",
    "0b14ae20-92b3-4db7-834f-ee6ba39ad080": "Many families play Sheikh Alafasy's recitation at fajr or in the evening, and children often learn short surahs by repeating after him. Keep the volume gentle, and if a recitation stops, simply press play again: the stream continues from the current point.",
    "3f5d8a52-dea9-4201-9575-a58adc8e9263": "Teachers often recommend Sheikh Al-Hussary's murattal to students starting hifz, because the pace allows them to repeat each ayah. Listening daily, even for ten minutes, helps the rules of tajweed become natural. The Quran radio page lists other reciters when you want variety.",
    "0155ec12-7308-468a-88dc-fcbd440e01da": "Listeners who enjoy the art of recitation often compare Sheikh Mustafa Ismail with Sheikh Abdul Basit and Sheikh Al-Minshawi. Sur Music's Quran radio page gathers stations for many of the great reciters, so you can move from one voice to another.",
    "5e1c31e7-7541-439a-9081-6f78508bb637": "Many people listen to Sheikh Al-Dosari's recitation late at night or before fajr, when the house is quiet. Headphones help you hear the detail of his voice. During Ramadan, the Ramadan guide on Sur Music suggests other ways to fill your day with recitation and learning.",
    "13a37b90-41f5-4b3e-9789-3e3a80fa2e45": "The station also carries the adhan at prayer times in Cairo, which some listeners abroad find comforting. If you want recitation without talk, choose a single-reciter station from the Quran radio page instead.",
    "598c4d0e-6b06-43fb-bff4-717c591213a9": "The World Service schedule repeats its main news through the day and fills the hours between with documentaries and interviews, so it is easy to dip in and out. On Sur Music, the English news page lists other international and national news stations for comparison.",
    "4ad5bdc7-01e5-47c9-a1f9-751671b4707e": "Weekend and evening shows lean more towards dance music. Capital also has regional services across the UK, and if you prefer older hits, Gold and the Heart decade stations play songs from the past.",
    "c4077677-dc2f-11e9-a8ba-52543be04c81": "Because it plays only one decade, Heart 80s is easy to leave on for hours without hearing anything too modern. The 80s and 90s radio page on Sur Music lists other retro stations from Britain, the USA and Europe.",
    "52bb00fe-dc31-11e9-a8ba-52543be04c81": "It is especially popular at weekends and during parties for people who were teenagers in the 1990s. The 80s and 90s radio page on Sur Music lists more stations with a similar sound, from Britain and beyond.",
    "0a1e0bb0-dc37-11e9-a8ba-52543be04c81": "Gold is a good choice for older relatives who miss the music of their youth. Set it as a favourite on their phone or speaker so it is one tap away. The old songs page lists oldies stations from other countries too.",
    "9f5d0645-ae1e-4e9f-9b2f-91fa63d5b1fa": "Weekday breakfast and drive-time shows are the busiest, with big-name presenters and former players. For other sports stations, including cricket and football commentary from other countries, see the sports radio page on Sur Music.",
    "240d28b9-7858-48d2-a816-9cf8e1875fe8": "SWR3 is especially popular in the morning, when its breakfast show mixes music with news and jokes. If you are learning German, try listening to the news at the top of each hour, where the language is clear and the stories repeat.",
    "1c3e8be2-5b14-4933-bad3-87cbc227cba4": "Deutschlandfunk is a good station to leave on while you work if you want to follow the day's events in depth. For culture and the arts, try its sister station Deutschlandfunk Kultur, also on Sur Music.",
    "10f16cf6-bc45-4b67-8f17-9758f249a61a": "Evenings are a good time for its longer features and radio plays. If you enjoy listening in German, the Germany radio page on Sur Music lists the main public and private stations, from news to pop. Programmes follow Central European Time, so evening features in Berlin arrive in the afternoon for listeners in the Americas.",
    "0de82079-04e7-407b-b616-e0726eba5244": "The morning show is the busiest part of the day, with traffic updates for Bavaria's motorways. For calmer music or news only, Bayerischer Rundfunk's other stations are listed on the Germany radio page.",
    "787eda99-1532-4ee0-b14e-fdb88ec71530": "BR24 is a good station to check in the morning before work or in the evening to catch up. For music with less news, Bayern 3 from the same broadcaster is a lively choice.",
    "e723f7f8-0db1-4bc5-a64c-64d8377f9f9a": "Ö3 is especially strong in the morning and at drive time, when news and traffic updates come often. For more alternative music from the same broadcaster, try FM4, which is also on Sur Music. Programmes follow Central European Time, and the station keeps up a steady mix of music and short news breaks all day.",
    "1e13ed4e-daa9-4728-8550-e08d89c1c8e7": "Evening and weekend shows often focus on specialist music, from electronic to hip-hop. If you are learning German, FM4 is a gentle start, because you can switch between English and German programmes during the day.",
    "d39ab442-6c34-4097-afd0-e298ac21e50c": "It is a good station to leave on during a long afternoon or to share with older family members who love the music of their youth. The France radio page on Sur Music lists other French music and news stations.",
    "36eba167-5c51-4421-98f0-d2cda24be928": "Because it focuses on music, NRJ Hits suits a workout, a car journey or a party. For French news and talk, see the France radio page, where public and private stations are listed together. Its playlist changes often, so it is also a quick way to hear which songs are new in France this week.",
    "f9ed1fa4-63d7-45a4-bdd6-48c5567f0f6b": "Its playlists are especially gentle in the evening. If you like calm music in other languages too, the relax and sleep and calm piano pages on Sur Music have soothing streams from around the world. Many listeners keep it on quietly in the background at the office, because it rarely breaks the calm mood.",
    "12e68964-5928-4623-b82e-4bf9a4963780": "Morning shows are the busiest, with interviews of politicians and lively debate. For French sport on other stations, and for music, the France radio page on Sur Music lists more options. Programmes follow Central European Time, and the talk can be fast, so listening regularly is the best way to get used to it.",
    "510aeeac-e7a0-41c2-aea2-e572e811ffe7": "News updates come at the top of the hour, with talk programmes in between. The English news page on Sur Music lists other American and international news stations, so you can hear more than one point of view.",
    "0b2c57db-885d-46d8-bbee-0651449759f1": "Evening programmes focus on political analysis and interviews. The English news page on Sur Music lists other American and international news services if you want to compare coverage. Programmes follow US Eastern Time, so prime-time shows reach Europe late at night.",
    "42c0308b-908d-4243-92e5-05d658ecb781": "Because the DJs change through the day, the morning, afternoon and evening shows each have their own character. KEXP's live sessions also appear on video elsewhere, but the radio stream is the best way to hear new music as it is discovered.",
    "960cf833-0601-11e8-ae97-52543be04c81": "Groove Salad is popular with people who need to concentrate for long periods, such as students and programmers. For other calm streams, the lo-fi, ambient and relax and sleep pages on Sur Music are good next steps.",
    "960c7c81-0601-11e8-ae97-52543be04c81": "It works well in the evening, when its mellow, retro mood is at its best. For more jazz and lounge music, the jazz radio page on Sur Music lists stations from around the world. Like all SomaFM channels, it relies on listener donations rather than adverts, so the music runs without interruption.",
    "9fe19f6a-6e9c-4c58-bdf1-4d8431934d09": "Radio Paradise also runs Mellow, Rock and World mixes, each with its own character, and several are on Sur Music. On Wi-Fi with good headphones, this lossless stream is one of the best-sounding stations you can play.",
    "766a0b33-3936-458b-ab92-db8500dccaf9": "Because there are no ads or presenters, Radio Swiss Jazz is a calm companion for long work sessions. The jazz radio page on Sur Music lists more jazz stations, from smooth to classic. It is also a good stream for a quiet dinner at home.",
    "00526b4f-47a3-432d-baca-f914c1273f0b": "Morning programmes are the busiest, with interviews and debate. For more Spanish stations, from music to all-news, see the Spain radio page on Sur Music. Programmes follow Central European Time, and evenings bring long sports shows, especially on match days. Weekend schedules lean even more towards football, with reports from grounds across Spain.",
    "de39fc19-0636-4d05-acbb-2aba2c0d1f7a": "It is a popular choice for parties and road trips, because almost every song is familiar. The 80s and 90s radio page on Sur Music lists more retro stations from Spain and around the world. The presenters keep the talk short, so the music runs almost non-stop, and the mix of Spanish and English songs means there is something familiar for most listeners.",
    "5d6b5573-d661-477a-82fc-1d0d03799679": "News comes in short blocks, so you can listen for ten minutes and get the main stories. For Spanish music, see the Spain radio page and the Latin radio page on Sur Music. It is a calm, reliable news station without music.",
    "30494962-3178-42e2-9b3e-60aa397f83d9": "Weekends are the busiest time, when Serie A football and other big events take place. For sports stations from other countries, see the sports radio page on Sur Music. Programmes are in Italian and follow Central European Time. Between events, the station carries interviews, results and analysis, so there is usually something to hear even on a quiet day.",
    "2a372113-4b74-41aa-a1e8-3dcb5d66de61": "JOY Türk is a good station to put on in the evening or on a quiet weekend morning. For more Turkish stations, from news to arabesk, see the Turkey radio page on Sur Music. Programmes follow Turkey time, three hours ahead of GMT, and the playlist leans towards well-known voices of Turkish slow pop, so many songs will feel familiar after a few days.",
    "1ca0c477-cdb5-4e7e-a6b2-db854e6b311d": "Damar music is often requested late at night, when the mood is most reflective. The Turkey radio page on Sur Music lists other Turkish stations, from pop to news. The station plays both classic singers of the genre and newer voices, so it is also a good way to learn the names that Turkish listeners love. Programmes follow Turkey time, three hours ahead of GMT.",
    "047fcfb5-9e59-478e-9e6a-a006cc401868": "Afternoon and evening shows in Cairo are the liveliest. For more Arabic music stations from Egypt, the Gulf and the Levant, see the Arabic radio page on Sur Music. Programmes follow Egypt time, and the station keeps a cheerful mix of new releases and classic songs throughout the day.",
    "ac15c045-6f16-4021-b35c-00b265b7201d": "Morning shows are popular for news and discussion, and evenings for music. The Kenya radio page on Sur Music lists other stations in Swahili, English and other Kenyan languages. Programmes follow East Africa Time, three hours ahead of GMT. Call-in shows are a big part of the station, so you will hear listeners' voices as well as the presenters'.",
    "d377fdb9-9136-47de-a1f4-6b02a1bc7f72": "Morning programmes are known for long conversations about current affairs, while evenings lean towards music. The Poland radio page on Sur Music lists other Polish stations. Programmes follow Central European Time. Because the station depends on its listeners' support, it carries few or no commercial adverts, and the talk is often long and relaxed.",
    "835070cd-bf45-4e48-88a4-e9f9a0d7dd9e": "Bulletins repeat through the day, so the same story may be heard several times, which helps learners. Programmes follow China Standard Time, eight hours ahead of GMT. The station covers national politics, the economy, science and society, and often carries official announcements first. For Chinese music rather than news, look at the China radio page on Sur Music.",
    "37acc36e-e070-4225-9d9f-d3c3610470fd": "Programmes follow a regular schedule of news and discussion. The Persian radio page on Sur Music lists other Persian-language stations, including music and news from different broadcasters. The stream is speech-based, so it suits listeners who want news and analysis rather than music. Programmes are presented by journalists in Persian, and the schedule includes regular news bulletins through the day and longer discussion programmes in the evening.",
}
