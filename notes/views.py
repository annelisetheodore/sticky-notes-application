from django.shortcuts import render, redirect, get_object_or_404
from .models import StickyNote
from .forms import StickyNoteForm


def note_list(request):
    """
    Display all sticky notes.

    Arguments:
        request: The HTTP request sent by the user.
    """

    notes = StickyNote.objects.all()

    return render(request, "notes/note_list.html", {"notes": notes})


def add_note(request):
    """
    Display the form and save a new sticky note.

    Arguments:
        request: The HTTP request sent by the user.
    """

    if request.method == "POST":
        form = StickyNoteForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("note_list")

    else:
        form = StickyNoteForm()

    return render(request, "notes/add_note.html", {"form": form})


def note_detail(request, note_id):
    """
    Display one individual sticky note.

    Arguments:
        request: The HTTP request sent by the user.
        note_id: The ID of the sticky note to display.
    """

    note = get_object_or_404(StickyNote, id=note_id)

    return render(request, "notes/note_detail.html", {"note": note})


def edit_note(request, note_id):
    """
    Edits the detail of a sticky note selected based on
    the note_id.

    Arguments:
        request: The HTTP request sent by the user.
        note_id: The ID of the sticky note to edit.
    """

    note = get_object_or_404(StickyNote, id=note_id)

    if request.method == "POST":
        form = StickyNoteForm(request.POST, instance=note)

        if form.is_valid():
            form.save()
            return redirect("note_detail", note_id=note.id)

    else:
        form = StickyNoteForm(instance=note)

    return render(
        request,
        "notes/edit_note.html",
        {"form": form, "note": note},
    )


def delete_note(request, note_id):
    """
    Deletes a sticky note selected based on
    the note_id.

    Arguments:
        request: The HTTP request sent by the user.
        note_id: The ID of the sticky note to delete.
    """
    note = get_object_or_404(StickyNote, id=note_id)

    if request.method == "POST":
        note.delete()
        return redirect("note_list")

    return render(
        request,
        "notes/delete_note.html",
        {"note": note},
    )


def test_note_list_displays_no_notes_message(self):
    """
    Test that a message is displayed when there are no notes.
    """
    response = self.client.get("/")

    self.assertEqual(response.status_code, 200)
    self.assertContains(response, "No sticky notes available.")
