
import random
import markdown2

from django.shortcuts import render, redirect
from . import util


def index(request):
    entries = util.list_entries()

    return render(request, "encyclopedia/index.html", {
        "entries": entries
    })

def title(request, title):
    content = util.get_entry(title)

    if content is None:
        return render(request, "encyclopedia/error.html", {
            "message": "Page not found."
        }, status=404)

    html_content = markdown2.markdown(content)

    return render(request, "encyclopedia/entry.html", {
        "title": title,
        "content": html_content
    })

def search(request):
    query = request.GET.get("q", "")
    entries = util.list_entries()
    results = []

    for entry in entries:
        if query.lower() in entry.lower():
            results.append(entry)

    for entry in entries:
        if entry.lower() == query.lower():
            return redirect("title", title=entry)

    return render(request, "encyclopedia/search_results.html", {
        "query": query,
        "matching_entries": results
    })


def new_page(request):
    return render(request, "encyclopedia/new_page.html")


def save_page(request):
    if request.method != "POST":
        return render(request, "encyclopedia/error.html", {
            "message": "Invalid request method."
        })

    page_title = request.POST.get("title", "")
    content = request.POST.get("content", "")

    if not page_title.strip() or not content.strip():
        return render(request, "encyclopedia/error.html", {
            "message": "Title and content cannot be empty."
        })

    if util.get_entry(page_title) is not None:
        return render(request, "encyclopedia/error.html", {
            "message": "A page with this title already exists."
        })

    util.save_entry(page_title, content)

    return redirect("title", title=page_title)


def edit_page(request, title):
    content = util.get_entry(title)

    if content is None:
        return render(request, "encyclopedia/error.html", {
            "message": "Page not found."
        })

    if request.method == "POST":
        new_content = request.POST.get("content", "")
        util.save_entry(title, new_content)

        return redirect("title", title=title)

    return render(request, "encyclopedia/edit_page.html", {
        "title": title,
        "content": content
    })


def random_page(request):
    entries = util.list_entries()

    if not entries:
        return render(request, "encyclopedia/error.html", {
            "message": "There are no encyclopedia entries."
        })

    random_entry = random.choice(entries)

    return redirect("title", title=random_entry)
