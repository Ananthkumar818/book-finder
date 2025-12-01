# finder/views.py
from django.shortcuts import render
import requests

BASE_SEARCH = "https://openlibrary.org/search.json"
BASE_WORK = "https://openlibrary.org"
COVERS = "https://covers.openlibrary.org/b/olid/{olid}-M.jpg"
REQUEST_TIMEOUT = 5  # seconds


def search_view(request):
    q = request.GET.get("q", "").strip()
    results = []
    total = 0

    if q:
        params = {"q": q}
        try:
            r = requests.get(BASE_SEARCH, params=params, timeout=REQUEST_TIMEOUT)
            r.raise_for_status()
        except requests.RequestException:
            context = {"query": q, "results": [], "total": 0, "error": "Search API unavailable."}
            return render(request, "finder/search.html", context)

        data = r.json()
        total = data.get("numFound", 0)
        docs = data.get("docs", [])[:30]  # limit results

        for d in docs:
            title = d.get("title") or "Untitled"
            author = ", ".join(d.get("author_name", [])) if d.get("author_name") else "Unknown"
            olid = None
            if d.get("cover_edition_key"):
                olid = d.get("cover_edition_key")
            elif d.get("edition_key"):
                eds = d.get("edition_key")
                if isinstance(eds, (list, tuple)) and eds:
                    olid = eds[0]
                elif isinstance(eds, str):
                    olid = eds

            cover = COVERS.format(olid=olid) if olid else None
            ol_link = f"{BASE_WORK}/books/{olid}" if olid else None

            results.append(
                {
                    "title": title,
                    "author": author,
                    "olid": olid,
                    "cover": cover,
                    "link": ol_link,
                }
            )

    context = {"query": q, "results": results, "total": total}
    return render(request, "finder/search.html", context)


def detail_view(request, olid):
    api_url = f"https://openlibrary.org/books/{olid}.json"
    book = {}

    try:
        r = requests.get(api_url, timeout=REQUEST_TIMEOUT)
        r.raise_for_status()
    except requests.RequestException:
        return render(request, "finder/detail.html", {"book": {}, "error": "Book details unavailable."})

    data = r.json()
    book["title"] = data.get("title", "Untitled")
    book["subtitle"] = data.get("subtitle")
    book["publish_date"] = data.get("publish_date")
    book["pages"] = data.get("number_of_pages")
    book["cover"] = COVERS.format(olid=olid)

    authors = []
    for a in data.get("authors", []):
        key = a.get("key")
        if not key:
            continue
        try:
            ar = requests.get(f"https://openlibrary.org{key}.json", timeout=REQUEST_TIMEOUT)
            ar.raise_for_status()
            author_data = ar.json()
            name = author_data.get("name")
            if name:
                authors.append(name)
        except requests.RequestException:
            continue

    book["authors"] = authors
    return render(request, "finder/detail.html", {"book": book})

