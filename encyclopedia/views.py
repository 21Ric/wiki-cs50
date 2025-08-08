from django.shortcuts import render
from markdown2 import Markdown
from . import util
from django.http import HttpResponseRedirect
from django.urls import reverse
from django import forms
import random

def index(request):
    return render(request, "encyclopedia/index.html", {
        "entries": util.list_entries()
    })

def entry(request, entry):
    markdowner = Markdown()
    entry_page = util.get_entry(entry)
    if entry_page is None:
        return render(request, "encyclopedia/NonExistingPage.html", {
            "entryTitle": entry
        })
    return render(request, "encyclopedia/entry.html", {
        "entry": markdowner.convert(entry_page),
        "entryTitle": entry
    })

def search(request):
    value = request.GET.get('q', '')
    if(util.get_entry(value) is not None):
        return HttpResponseRedirect(reverse("entry", kwargs={'entry': value}))
    else:
        subStringEntries = []
        for entry in util.list_entries():
            if value.upper() in entry.upper():
                subStringEntries.append(entry)

        return render(request, "encyclopedia/index.html", {
            "entries": subStringEntries,
            "search": True,
            "value": value
        })
    
class NewPageForm(forms.Form):
    title = forms.CharField(label="Title")
    content = forms.CharField(widget=forms.Textarea, label="Markdown Content")

def create(request):
    if request.method == "POST":
        form = NewPageForm(request.POST)
        if form.is_valid():
            title = form.cleaned_data["title"]
            content = form.cleaned_data["content"]

            if util.get_entry(title) is not None:
                # Pagina già esistente
                return render(request, "encyclopedia/create.html", {
                    "form": form,
                    "error": True,
                    "title": title
                })

            util.save_entry(title, content)
            return HttpResponseRedirect(reverse("entry", kwargs={'entry': title}))
    else:
        form = NewPageForm()
    return render(request, "encyclopedia/create.html", {
        "form": form
    })

def random_page(request):
    entries = util.list_entries()
    if not entries:
        return HttpResponseRedirect(reverse("index"))
    title = random.choice(entries)
    return HttpResponseRedirect(reverse("entry", kwargs={'entry': title}))

def edit(request, entry):
    if request.method == "POST":
        content = request.POST.get("content", "")
        util.save_entry(entry, content)  # sovrascrive
        return HttpResponseRedirect(reverse("entry", kwargs={"entry": entry}))

    content = util.get_entry(entry)
    if content is None:
        return render(request, "encyclopedia/NonExistingPage.html", {"entryTitle": entry})

    return render(request, "encyclopedia/edit.html", {"title": entry, "content": content})