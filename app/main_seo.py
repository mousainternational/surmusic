# © 2026 Mousa International Software House. All rights reserved.
"""Google title, description and questions of each main page.

The questions are the words people really type (how to, why, what is, online, FM, podcast), collected from search
suggestions in December 2026. Every answer must be true for this site. A title set in the admin panel still wins."""

META = {
    "/genre/quran": ("Listen to Quran Radio Live Online — Tilawat 24/7",
                     "Listen to the Quran online free: live Quran radio with tilawat by famous qaris, recitation with translation, 24 hours a day. No app needed."),
    "/genre/naat": ("Naat Radio Live Online — Naat Sharif, Hamd & Nasheed",
                    "Listen to Naat Sharif online free: naat, hamd and nasheed on live Islamic radio in Urdu, Punjabi and Arabic, and naat podcasts. No download, no sign-up."),
    "/genre/islamic": ("Islamic Radio Live Online — Bayan, Dars & Lectures",
                       "Free Islamic radio online: bayan, dars, hadith, Quran and Islamic lectures in Urdu, English, Arabic and more. Live in your browser."),
    "/genre/qawwali": ("Qawwali Radio Online — Listen to Live Sufi Qawwali",
                       "Listen to qawwali online free: live Sufi radio with Nusrat Fateh Ali Khan, the Sabri Brothers and more. What qawwali is, and where to begin."),
    "/genre/news": ("News Radio Live Online — Urdu, Hindi & World News",
                    "Listen to live news radio online: Pakistani, Indian, Arabic and world news stations with headlines and talk. Free on phone and computer."),
    "/genre/sports": ("Live Cricket Commentary & Sports Radio Online",
                      "Listen to live cricket commentary, football and sports talk on online radio, free. How to find match audio, and what to do when a station is silent."),
    "/genre/health": ("Health Radio Online — Fitness & Mental Wellbeing Talk",
                      "Free health radio online: doctors, fitness, food, sleep and mental wellbeing, live from stations around the world. Listen while you walk or cook."),
    "/genre/education": ("Educational Radio Online — Lectures, Science, Language",
                         "Learn by listening: free educational radio online with lectures, science, history, language lessons and school programmes, live in your browser."),
    "/genre/kids": ("Kids Radio Online — Songs, Rhymes & Bedtime Stories",
                    "Free kids radio online: children's songs, nursery rhymes and stories without a screen. Live stations for families, for the car and for bedtime."),
    "/podcasts": ("Podcasts Online Free — Urdu, Islamic, Cricket, News",
                  "Listen to podcasts online free, with no app and no account: Urdu, Islamic, cricket, sports, health, education, news and stories. Search a show and press play."),
    "/genre/music": ("Music Radio Online — Live Songs, Free, All Genres",
                     "Listen to music radio online free: Bollywood, Pakistani, English, Punjabi, ghazal, pop and rock, live from stations worldwide. Nothing to download."),
    "/bollywood": ("Bollywood Radio Online — Live Hindi Songs, Old & New",
                   "Listen to Bollywood radio online free: new Hindi songs, 90s hits, old film songs and romantic music, live from Indian stations and around the world."),
    "/lollywood": ("Pakistani Songs Radio Online — Urdu, Punjabi & Ghazal",
                   "Listen to Pakistani songs online free on live radio: Lollywood film songs, Urdu pop, Coke Studio style, Punjabi hits, ghazal and qawwali."),
    "/hollywood": ("English Songs Radio Online — Top 40, Pop & 80s Hits",
                   "Listen to English songs online free on live radio: Top 40, pop, 80s and 90s hits and film soundtracks from stations in the US, UK and beyond."),
    "/genre/punjabi": ("Punjabi Radio Live Online — Bhangra & Punjabi Songs",
                       "Listen to Punjabi radio online free: bhangra, folk, new Punjabi songs and talk from Punjab, the UK, Canada and the USA. Live, no app needed."),
    "/genre/ghazal": ("Ghazal Radio Online — Mehdi Hassan & Jagjit Singh",
                      "Listen to ghazals online free: live radio with Mehdi Hassan, Ghulam Ali, Jagjit Singh, Iqbal Bano and more, in Urdu and Hindi."),
    "/genre/relax-sleep": ("Sleep Sounds & Relaxing Music for Sleep — Free Radio",
                           "Relaxing music for sleep and calm sounds on live radio: soft piano, ambient, rain and nature. Free all night, with a sleep timer that stops it for you."),
    "/country/pakistan": ("FM Radio Pakistan Live Online — All Pakistani Stations",
                          "Listen to Pakistan FM radio live online: FM stations from Karachi, Lahore, Islamabad and more, with music, news and cricket. Free from any country."),
}

QUESTIONS = {
    "/genre/quran": [
        ("How can I listen to Quran radio online?", "Choose a station on this page and press play. The recitation starts in your browser, on a phone or a computer, and there is nothing to install."),
        ("Can I listen to the Quran with translation?", "Yes. Some stations recite in Arabic and then read the meaning in Urdu, English or another language. The language or the word translation is usually part of the station name."),
        ("Can I leave Quran radio on while I sleep?", "Yes. Open the timer in the player and choose 15, 30, 60 or 90 minutes, and the sound stops by itself."),
        ("Why does Quran radio go silent sometimes?", "There is often a real pause between two surahs. If it stays silent for more than a minute, the station's own server is probably having trouble. Try the next one on the list."),
    ],
    "/genre/naat": [
        ("What is a naat?", "A naat is a poem in praise of the Prophet Muhammad (peace be upon him). It is usually recited without music. A hamd is a poem in praise of Allah."),
        ("How can I listen to Naat Sharif online?", "Press play on a station here. Only a few stations play nothing but naat, so the list also has Urdu and Punjabi Islamic stations. To hear naat straight away, open the podcasts page and search for naat or the name of a naat khwan."),
        ("Are there naats without music?", "Yes. Many reciters use only the voice, or a daf. Stations differ, so listen for a few minutes and save the one you like as a favourite."),
        ("Can I hear special naats in Rabi ul Awwal and Ramadan?", "Many stations change their programmes in those months and play more naat and live gatherings. The times are set by each station."),
    ],
    "/genre/islamic": [
        ("How can I listen to Islamic lectures online?", "For a live programme, press play on a station here. To choose the speaker and the topic yourself, open the podcasts page, where each lecture is a separate episode."),
        ("What can I hear on Islamic radio?", "Quran recitation, tafsir, hadith, bayan, answers to everyday questions, naat and nasheed. Many stations also carry the adhan of their own city."),
        ("Is there Islamic radio in Urdu and English?", "Yes. There are stations in Urdu, English, Arabic, Bengali, Hindi and other languages. The language is shown with most stations."),
        ("Why is the adhan on the radio different from my prayer time?", "The station plays the adhan of its own city. For your prayers, follow the times of the place where you are."),
    ],
    "/genre/qawwali": [
        ("What is qawwali?", "Qawwali is Sufi devotional singing from South Asia. One or two lead singers are joined by a group, with harmonium, tabla and hand claps, and a piece can last fifteen minutes or more."),
        ("What is the difference between qawwali and ghazal?", "A ghazal is a form of poetry, usually sung quietly by one voice. Qawwali is sung by a group and builds up slowly. A qawwali party may also sing the words of a ghazal."),
        ("Who are the most famous qawwals?", "Nusrat Fateh Ali Khan, the Sabri Brothers, Aziz Mian and Rahat Fateh Ali Khan are the names most listeners begin with."),
        ("How can I listen to qawwali online?", "Press play on a station above. Sufi stations mix qawwali with folk and kafi, so stay for a few songs before you change."),
    ],
    "/genre/news": [
        ("How can I listen to live news on the radio online?", "Pick a news station and press play. Most give the headlines at the top of the hour, with talk and reports in between."),
        ("Can I listen to Pakistani and Indian news from abroad?", "Yes. An online stream works from any country as long as the station allows it. A few stations limit some programmes to their own country."),
        ("Why listen to news on the radio instead of reading it?", "You can follow it while you drive, cook or work, and you hear people explain a story in their own words. Many also find it easier on the eyes."),
        ("Is there a news podcast I can play later?", "Yes. The podcasts page has news shows, and you can start an episode whenever it suits you."),
    ],
    "/genre/sports": [
        ("How can I listen to live cricket commentary online?", "Open this page near the start of the match and try the sports stations of the two countries that are playing. When a station has the radio rights, its commentary is in the live stream."),
        ("Why can I not hear the commentary on a sports station?", "Match rights are sold country by country. Some stations must play music or talk on their online stream during a match, even when the commentary is on their FM signal."),
        ("Is audio commentary quicker than a score app?", "Usually not. A live stream runs some seconds behind the ground, so a score app may show the wicket first. You listen for the description, not for the speed."),
        ("Can I hear football and other sports here?", "Yes. The list has football, cricket, American sports and general sports talk from many countries."),
        ("Are there cricket and sports podcasts?", "Yes. On the podcasts page you can search for cricket or sport and play match reviews and interviews at any time."),
    ],
    "/genre/health": [
        ("What do people talk about on health radio?", "Food, exercise, sleep, stress, common illnesses and how to look after family members. Many stations invite doctors and answer listeners' calls."),
        ("Are there mental health podcasts I can listen to free?", "Yes. Open the podcasts page and search for mental health. Episodes play free in your browser."),
        ("Can health radio replace a doctor?", "No. A programme speaks to everybody at once and cannot know your history. Take a symptom or a question about medicine to a doctor or a pharmacist."),
        ("How can I listen while I exercise?", "On a computer or phone, press play and keep the page open. The free Android app keeps playing with the screen off, which is easier on a walk."),
    ],
    "/genre/education": [
        ("How can I learn from the radio?", "Choose one programme and listen at the same time each day. Twenty minutes that you keep up is worth more than two hours once a month."),
        ("Can I learn English by listening to the radio?", "Radio helps a lot with listening and pronunciation. Begin with slow news or talk, listen to the same programme for a few weeks, and write down a few new words each day."),
        ("Are there education podcasts for students and teachers?", "Yes. On the podcasts page, search for education, science, history or the subject you need."),
        ("Why use radio when there is video?", "Radio leaves your eyes and hands free, uses much less data than video, and has fewer things to distract you."),
    ],
    "/genre/kids": [
        ("What can children listen to online for free?", "Songs, nursery rhymes, stories and family shows. Press play on a station here, or find a story podcast when you want to choose the episode."),
        ("Is kids radio safe to leave on?", "The stations here are made for children and families, but each station chooses its own programmes and adverts. Listen for a while yourself first."),
        ("Can radio help children fall asleep?", "A calm story or soft music at the same time every night helps many children settle. Keep it quiet and use the timer so it stops by itself."),
        ("Are there podcasts for kids?", "Yes. Open the podcasts page and look for kids or stories."),
    ],
    "/podcasts": [
        ("What is a podcast and how does it work?", "A podcast is a radio-style show that comes out in episodes. You choose the episode, start it when you like, and stop or go back at any time."),
        ("How can I listen to podcasts online for free?", "Search for a show or a person on this page, open it and press play on an episode. It plays in your browser. You need no app and no account."),
        ("How do I find a podcast by name?", "Type the name of the show, the host or the subject in the search box above. If nothing comes up, try fewer words."),
        ("What is the difference between radio and a podcast?", "Radio is live and the same for everybody. A podcast is recorded, so you choose what to hear and when."),
        ("Are the podcasts free?", "Yes. Listening on Sur Music is free. Each podcast belongs to its podcaster, and the audio plays from the podcaster's own server."),
        ("How often is the list updated?", "The list of shows refreshes by itself about every 12 hours, and each show's episodes are read again about every hour."),
    ],
    "/genre/music": [
        ("How can I listen to music online without downloading?", "Press play on a station. The songs stream straight to your browser and nothing is saved on your phone."),
        ("Can I choose the song on online radio?", "No, the station chooses, just like FM. If you want to play your own songs in your own order, use the free music player on this site."),
        ("How can I find out which song is playing?", "Many stations send the name of the song, and the player shows it when they do. For the others, use a song recognition app on your phone."),
        ("Which music radio is best for work or study?", "Try something without words, such as soft piano, lo-fi or classical. Songs in a language you understand pull your attention away."),
    ],
    "/bollywood": [
        ("How can I listen to Bollywood songs online for free?", "Press play on any station on this page. Hindi songs play all day in your browser, with no download and no account."),
        ("Is there a radio station for old Hindi songs?", "Yes. Look for words such as retro, old, gold or a decade in the station name. Those stations play film songs from the 1950s to the 1990s."),
        ("Can I listen to Indian FM radio from another country?", "Yes, through the station's online stream. A few Indian stations limit their stream to India, so if one is silent, try another."),
        ("Which Bollywood singers will I hear?", "Lata Mangeshkar, Kishore Kumar, Mohammed Rafi, Asha Bhosle, Kumar Sanu, Shreya Ghoshal and Arijit Singh are played most often."),
    ],
    "/lollywood": [
        ("How can I listen to Pakistani songs online for free?", "Choose a station here and press play. You will hear Urdu, Punjabi and other Pakistani songs live, on any phone or computer."),
        ("What is Lollywood?", "Lollywood is the name people use for the Pakistani film industry that grew up in Lahore. The word joins Lahore and Hollywood."),
        ("Where can I listen to Pakistani FM radio?", "On the Pakistan FM radio page. It lists FM stations from Karachi, Lahore, Islamabad and other cities."),
        ("Can I hear old Pakistani film songs?", "Yes. Stations play Noor Jehan, Mehdi Hassan, Ahmed Rushdi and Runa Laila, most of all late at night and at weekends."),
    ],
    "/hollywood": [
        ("How can I listen to English songs online?", "Press play on a Top 40 or pop station here. It streams free in your browser from the US, the UK and many other countries."),
        ("What does Top 40 radio mean?", "Top 40 is a station that plays the current hits again and again, taken from the charts of the week. If you hear the same song twice in a morning, that is why."),
        ("Is there a station for 80s and 90s English songs?", "Yes. Many stations play only one decade. Look for 80s, 90s, classic hits or gold in the name."),
        ("Can English songs help me learn English?", "English songs help with rhythm and everyday phrases. For clear sentences, talk radio and podcasts work better."),
    ],
    "/genre/punjabi": [
        ("How can I listen to Punjabi radio online?", "Press play on a station above. It works in Pakistan, India, the UK, Canada, the USA or wherever you live."),
        ("What is bhangra?", "Bhangra began as a harvest dance of Punjab, danced to the dhol. In Britain and Canada it was later mixed with pop, reggae and hip hop."),
        ("Is there Punjabi radio in the UK, Canada and the USA?", "Yes. Large Punjabi communities there run their own stations, with local news, phone-in shows and new songs."),
        ("Can I hear old Punjabi folk songs?", "Yes. Some stations play folk singers such as Alam Lohar, Tufail Niazi and Surinder Kaur, often early in the morning."),
    ],
    "/genre/ghazal": [
        ("What is a ghazal?", "A ghazal is a poem made of couplets. Each couplet can stand alone, and the second lines share a rhyme. It is mostly about love, loss and longing."),
        ("How can I listen to ghazals online for free?", "Choose a station here and press play. Evening is a good time, because many stations keep their slow songs for the night."),
        ("Who are the best-known ghazal singers?", "Mehdi Hassan, Ghulam Ali, Farida Khanum, Iqbal Bano, Begum Akhtar and Jagjit Singh."),
        ("Which poets wrote the famous ghazals?", "Mir, Ghalib, Faiz Ahmed Faiz, Ahmad Faraz and Parveen Shakir are among the poets sung most often."),
    ],
    "/genre/relax-sleep": [
        ("How can I fall asleep with relaxing music?", "Choose something slow and without words, keep it only just loud enough to hear, and set the timer to 30 or 60 minutes. Use the same station every night so your mind learns the signal."),
        ("Can I play sleep sounds all night?", "Yes. The stations here run day and night. Most people need the sound only while they fall asleep, so the timer is kinder to your battery and your data."),
        ("Is there sleep music without ads?", "Some calm stations have no adverts at all and some have a few. Each station decides. Listen to one in the evening before you use it at night."),
        ("Which sounds are best for sleep?", "Steady ones: rain, waves, a fan, soft piano or slow ambient music. Sudden changes wake people up, so avoid stations with talk."),
        ("Is it safe to sleep with earphones?", "A small speaker near the bed is better. Earphones can press on the ear, and they hide sounds you may need to hear."),
    ],
    "/country/pakistan": [
        ("How can I listen to Pakistan FM radio online?", "Press play on a station here. It plays through the internet, so it works outside the city of the station and outside Pakistan too."),
        ("Can I listen to Pakistani radio from the UK, USA, UAE or Saudi Arabia?", "Yes. The stream is the same everywhere. If a station does not start, it is usually off air for a while, so try again later."),
        ("How can I listen to FM radio on a phone without earphones?", "The FM app of a phone needs earphones because the wire is its aerial. Online radio uses the internet instead, so it plays through the loudspeaker."),
        ("Which FM stations are popular in Pakistan?", "FM 100, FM 101, Mast FM 103, Hot FM 105, Hum FM and City FM 89 are among the best known. Search for the name or the number."),
        ("Can I hear cricket commentary on Pakistani radio?", "On match days some stations carry commentary when they have the rights. The sports page lists sports stations in one place."),
    ],
}


def meta_for(path):
    """(title, description) of a main page, or None."""
    return META.get((path or "/").split("?")[0])


def questions(path):
    return list(QUESTIONS.get(path, []))
