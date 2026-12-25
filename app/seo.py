"""SEO helpers: page metadata, canonical URLs and JSON-LD."""
from flask import current_app, request, url_for

from .settings import get_settings, page_seo
from .util import plain_text


def absolute(path):
    return current_app.config["SITE_URL"] + path


def media_url(name, absolute_url=False):
    if not name:
        return None
    path = url_for("public.media", name=name)
    return absolute(path) if absolute_url else path


def fit_title(title, brand, limit=60):
    """A title of at most 60 characters (what Google shows in full). The brand name is added only while it still fits;
    a longer title keeps its first part and its keywords."""
    full = f"{title} | {brand}"
    if len(full) <= limit:
        return full
    if len(title) <= limit:
        return title
    head = title.split(" — ")[0]
    if len(head) <= limit:
        return f"{head} | {brand}" if len(head) + len(brand) + 3 <= limit else head
    cut = head[:limit].rsplit(" ", 1)[0]
    return cut.rstrip(" ,&-:|")


def fit_description(text, limit=160):
    """A Google snippet of at most 160 characters that ends on a full sentence when it can (no "…" in the middle of a
    thought). A text with no sentence end in its first 160 characters is cut at a word as before."""
    full = plain_text(text, 10000)
    if len(full) <= limit:
        return full
    head = full[:limit + 1]                       # one extra character, so a sentence that ends exactly at the limit counts
    end = max(head.rfind(". "), head.rfind("! "), head.rfind("? "))
    if end >= 70:
        return head[:end + 1]
    return plain_text(full, limit)


def page_ld(kind, name, description=""):
    """A simple schema.org page record (WebPage, ContactPage, AboutPage) for pages with nothing richer."""
    return {"@context": "https://schema.org", "@type": kind, "name": name, "description": description,
            "url": absolute(request.path), "inLanguage": "en",
            "isPartOf": {"@type": "WebSite", "name": "Sur Music Radio", "url": absolute("/")}}


def build_meta(title=None, description=None, page=None, noindex=False, canonical_path=None):
    s = get_settings()
    override = page_seo(page) if page else {}
    path = canonical_path if canonical_path is not None else request.path
    from .main_seo import meta_for
    own = None if noindex else meta_for(path)         # a main category page: its own title and description (the admin panel still wins)
    if own:
        title, description = own
    title = override.get("title") or title or s["seo_default_title"]
    description = override.get("description") or description or s["seo_default_description"]
    if title != s["seo_default_title"] and s["site_name"] not in title:
        title = fit_title(title, s["site_name"])
    img = media_url(s["seo_og_image"], True) if s.get("seo_og_image") else \
        absolute(url_for("static", filename="img/og-default.png"))
    from .main_pages import listed
    meta = {
        "title": title,
        "description": fit_description(description, 160),
        "canonical": absolute(path),
        "image": img,
        "noindex": noindex,
        "site_name": "Sur Music",
        "google_verification": s.get("google_site_verification", ""),
        "bing_verification": s.get("bing_site_verification", ""),
    }
    if not listed(path):                              # open for visitors, not offered to search engines (links are still followed)
        meta["robots"] = "noindex, follow"
    return meta


OWNER_ID = "https://www.mousainternational.com/#organization"      # the same id is used on every website of the company


def owner_ld():
    """The company behind Sur Music, as its own website describes it."""
    s = get_settings()
    return {"@type": "Organization", "@id": OWNER_ID, "name": "Mousa International",
            "alternateName": list(dict.fromkeys(["Mousa International Software House", s["owner_name"], s["owner_brand"]])),
            "url": s.get("owner_url") or "https://www.mousainternational.com/"}


def organization_ld():
    """Sur Music as a brand: one name, its logo and its own profiles, and the company that owns it."""
    s = get_settings()
    data = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "@id": absolute("/") + "#organization",
        "name": "Sur Music",
        "alternateName": ["Sur Music Radio", s["site_full_name"], "Sur Music Player & Radio"],
        "url": absolute("/"),
        "logo": absolute(url_for("static", filename="img/surmusic-logo.svg")),
        "description": "Sur Music is a free website and Android app for live radio from over 200 countries, Quran, naat, news and podcasts.",
        "parentOrganization": owner_ld(),
    }
    same_as = [s[k] for k in ("social_facebook", "social_youtube", "social_x", "social_instagram", "social_tiktok")
               if s.get(k)] + ["https://play.google.com/store/apps/details?id=com.mousainternational.surmusic"]
    data["sameAs"] = same_as
    return data


def website_ld():
    s = get_settings()
    return {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": "Sur Music Radio",
        "alternateName": [s["site_name"], s["site_full_name"], "SurMusic", "Sur Music Player", "surmusicradio.com"],
        "url": absolute("/"),
        "publisher": {"@id": absolute("/") + "#organization"},
        "potentialAction": {
            "@type": "SearchAction",
            "target": absolute("/search") + "?q={search_term_string}",
            "query-input": "required name=search_term_string",
        },
    }


def webapp_ld():
    s = get_settings()
    return {
        "@context": "https://schema.org",
        "@type": "WebApplication",
        "name": s["site_full_name"],
        "url": absolute("/"),
        "applicationCategory": "MultimediaApplication",
        "operatingSystem": "Any (web browser), Android",
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "author": owner_ld(),
    }


def android_app_ld():
    """The paid Android app, described for Google (Download page)."""
    s = get_settings()
    return {
        "@context": "https://schema.org",
        "@type": "SoftwareApplication",
        "name": "Sur Music for Android",
        "applicationCategory": "MultimediaApplication",
        "operatingSystem": "Android 8.0+",
        "url": absolute("/download"),
        "description": "Live radio with background play, lock-screen controls, 15 player themes, equalizer with bass boost, voice commands (English, Urdu, Hindi), sleep timer, a modern streaming engine for live news radio (HLS, AAC, MP3) free to download with all themes and small ad banners; Pro only removes the ads (US$5 per year, one account, one phone). On iPhone and iPad, add Sur Music to the Home Screen from Safari.",
        "featureList": ["15 Now Playing themes (3 free on the website)", "Equalizer, bass boost and loudness", "Voice commands in English, Urdu and Hindi",
                        "Sleep timer", "Modern streaming engine: live news radio, HLS, AAC and MP3 streams", "Background play and lock-screen controls", "Free with ads and all themes; Pro (no ads) US$5 per year"],
        "offers": {"@type": "Offer", "price": "5.00", "priceCurrency": "USD", "url": absolute("/download"),
                   "description": "Yearly subscription"},
        "author": owner_ld(),
    }


def breadcrumb_ld(items):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": absolute(p)}
                            for i, (n, p) in enumerate(items)],
    }


def faq_ld(markdown_text):
    """Build FAQPage data from '### Question' blocks."""
    items, q, answer = [], None, []
    for line in (markdown_text or "").splitlines():
        if line.startswith("### "):
            if q:
                items.append((q, " ".join(answer).strip()))
            q, answer = line[4:].strip(), []
        elif q and line.strip():
            answer.append(line.strip())
    if q:
        items.append((q, " ".join(answer).strip()))
    if not items:
        return None
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": qq,
                        "acceptedAnswer": {"@type": "Answer", "text": plain_text(a, 500)}} for qq, a in items],
    }


def station_ld(st, path):
    """schema.org RadioStation for a station page."""
    data = {"@context": "https://schema.org", "@type": "RadioStation", "name": st.get("name", ""),
            "url": absolute(path)}
    if st.get("favicon"):
        data["logo"] = st["favicon"]
    if st.get("country"):
        data["areaServed"] = st["country"]
    if st.get("tags"):
        data["keywords"] = st["tags"]
    if st.get("homepage"):
        data["sameAs"] = st["homepage"]
    if st.get("language"):
        data["knowsLanguage"] = st["language"]
    if st.get("state") or st.get("country"):
        data["address"] = {"@type": "PostalAddress",
                           **({"addressLocality": st["state"]} if st.get("state") else {}),
                           **({"addressCountry": st["country"]} if st.get("country") else {})}
    return data



def article_ld(post, author):
    """schema.org Article for a guide in /blog."""
    s = get_settings()
    return {
        "@context": "https://schema.org", "@type": "Article", "headline": post["title"],
        "description": post["description"], "datePublished": post["date"],
        "dateModified": post.get("updated", post["date"]), "inLanguage": "en",
        "author": owner_ld(),
        "publisher": {"@type": "Organization", "name": s["owner_name"],
                      "logo": {"@type": "ImageObject", "url": absolute(url_for("static", filename="img/mousa-globe-512.png"))}},
        "mainEntityOfPage": absolute(f"/blog/{post['slug']}"),
        "image": absolute(url_for("static", filename="img/og-default.png")),
    }


def collection_ld(name, description, path, stations, limit=20):
    """CollectionPage + ItemList of the stations on a genre / country page (helps Google and AI answer engines)."""
    items = []
    for i, st in enumerate(stations[:limit], 1):
        if not st.get("uuid"):
            continue
        import re as _re
        slug = _re.sub(r"[^a-z0-9]+", "-", (st.get("name") or "station").lower()).strip("-")[:60] or "station"
        items.append({"@type": "ListItem", "position": i, "name": st.get("name", ""),
                      "url": absolute(f"/station/{st['uuid']}/{slug}")})
    data = {"@context": "https://schema.org", "@type": "CollectionPage", "name": name, "url": absolute(path),
            "description": plain_text(description, 300), "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Sur Music", "url": absolute("/")}}
    if items:
        data["mainEntity"] = {"@type": "ItemList", "numberOfItems": len(items), "itemListElement": items}
    return data


def faq_items_ld(items):
    """FAQPage from [(question, answer), …] that are also shown on the page."""
    if not items:
        return None
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": plain_text(a, 500)}} for q, a in items]}


def topic_keywords(info):
    """A short keywords list (Google ignores it; some smaller search engines still read it)."""
    label = info["label"]
    words = [f"{label} radio", f"{label} radio live", f"{label} radio online", f"listen {label} radio free",
             f"free {label} radio stations", f"{label} FM online", f"{label} internet radio", f"{label} radio stations near me",
             "live radio", "online radio", "listen to radio online", "internet radio", "FM radio online", "free radio"]
    if info.get("native"):
        words.append(info["native"].split("·")[0].strip())
    return ", ".join(words)[:330]
