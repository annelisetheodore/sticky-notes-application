from django.core.exceptions import ValidationError
from django.db import models
from django.test import TestCase

from .models import StickyNote


class StickyNoteModelTest(TestCase):
    """
    Tests for the StickyNote model.
    """

    def test_create_sticky_note(self):
        """
        Test that a sticky note can be created and saved.
        """
        note = StickyNote.objects.create(
            title="My First Note", content="This is my first sticky note."
        )

        # Check if the note saved.
        self.assertEqual(note.title, "My First Note")
        self.assertEqual(note.content, "This is my first sticky note.")
        self.assertEqual(StickyNote.objects.count(), 1)

    def test_sticky_note_string_representation(self):
        """
        Test that the string representation of a sticky note
        returns its title.
        """
        note = StickyNote.objects.create(
            title="Shopping List", content="Milk, bread and eggs."
        )

        self.assertEqual(str(note), "Shopping List")

    def test_sticky_note_title_max_length(self):
        """
        Test that the title field has a maximum length of 200 characters.
        """
        title_field = StickyNote._meta.get_field("title")

        self.assertEqual(title_field.max_length, 200)

    def test_sticky_note_content_field_type(self):
        """
        Test that the content field is a TextField.
        """
        content_field = StickyNote._meta.get_field("content")

        self.assertIsInstance(content_field, models.TextField)

    def test_sticky_note_title_required(self):
        """
        Test that the title field cannot be left blank.
        """
        note = StickyNote(title="", content="Test content.")

        with self.assertRaises(ValidationError):
            note.full_clean()

    def test_sticky_note_content_required(self):
        """
        Test that the content field cannot be left blank.
        """
        note = StickyNote(title="Test title", content="")

        with self.assertRaises(ValidationError):
            note.full_clean()

    def test_sticky_note_title_exceeds_max_length(self):
        """
        Test that a title exceeding 200 characters fails validation.
        """
        note = StickyNote(title="A" * 201, content="Test content.")

        with self.assertRaises(ValidationError):
            note.full_clean()


class NoteListViewTest(TestCase):
    """
    Tests for the note_list view.
    """

    def test_note_list_displays_all_notes(self):
        """
        Test that all sticky notes are displayed.
        """

        # Create two sticky notes.
        StickyNote.objects.create(
            title="Shopping List", content="Milk, bread and eggs."
        )

        StickyNote.objects.create(
            title="Work Tasks", content="Complete project."
        )

        # Send a GET request to the notes page.
        response = self.client.get("/")

        # Check that the page loads successfully.
        self.assertEqual(response.status_code, 200)

        # Get the notes from the response context.
        notes = response.context["notes"]

        # Check that both notes are passed to the template.
        self.assertEqual(len(notes), 2)

        # Check that the details of both notes are correct.
        self.assertEqual(notes[0].title, "Shopping List")
        self.assertEqual(notes[0].content, "Milk, bread and eggs.")

        self.assertEqual(notes[1].title, "Work Tasks")
        self.assertEqual(notes[1].content, "Complete project.")

        # Verify that the actual rendered HTML contains
        # the note titles and content.
        self.assertContains(response, "Shopping List")
        self.assertContains(response, "Milk, bread and eggs.")

        self.assertContains(response, "Work Tasks")
        self.assertContains(response, "Complete project.")


class AddNoteViewTest(TestCase):
    """
    Tests for the add_note view.
    """

    def test_note_added_saves(self):
        """
        Test the sticky note added saves to
        the database.
        """

        # Submit the form to create a new sticky note.
        response = self.client.post(
            "/add/",
            {"title": "Grocery list", "content": "Chicken, Meat, Fish."},
        )

        # Test that the sticky note was created and saved.
        note = StickyNote.objects.get(title="Grocery list")

        self.assertEqual(note.title, "Grocery list")
        self.assertEqual(note.content, "Chicken, Meat, Fish.")
        self.assertEqual(StickyNote.objects.count(), 1)

        # Check that the user is redirected to the notes list.
        self.assertRedirects(response, "/")

    def test_invalid_form_submission(self):
        """
        Test that if invalid data is submitted by the user,
        the app returns to the add_note form page and asks
        the user to enter valid data.
        """

        # Submit the form with the title missing.
        response = self.client.post(
            "/add/", {"title": "", "content": "Chicken, Meat, Fish."}
        )

        # Check that the add_notes form page loads
        # successfully.
        self.assertEqual(response.status_code, 200)

        # Check that the form was displayed again.
        self.assertTemplateUsed(response, "notes/add_note.html")

        # Check that the form contains validation errors.
        self.assertTrue(response.context["form"].errors["title"])

        # Confirm that no sticky note was saved if invalid
        # data was submitted.
        self.assertEqual(StickyNote.objects.count(), 0)


class NoteDetailViewTest(TestCase):
    """
    Tests for the note_detail view.
    """

    def test_note_detail_displays_note(self):
        """
        Test that note_detail function displays the
        selected note detail.
        """
        # Create a sticky note.
        note = StickyNote.objects.create(
            title="Shopping List", content="Milk, bread and eggs."
        )

        # Request the detail page for the selected note.
        response = self.client.get(f"/note/{note.id}/")

        # Confirm the app successfully displays the detail page.
        self.assertEqual(response.status_code, 200)

        # Check that the correct note details are passed to the template.
        note_from_response = response.context["note"]
        self.assertEqual(note_from_response.title, "Shopping List")
        self.assertEqual(note_from_response.content, "Milk, bread and eggs.")

        # Check that the note details appear on the webpage.
        self.assertContains(response, "Shopping List")
        self.assertContains(response, "Milk, bread and eggs.")

    def test_note_detail_returns_404_if_note_does_not_exist(self):
        """
        Tests whether note_detail returns 404 if the note
        selected does not exist
        """

        # Request a note that does not exist.
        response = self.client.get("/note/999/")

        # Confirm the request returns a 404 status code.
        self.assertEqual(response.status_code, 404)


class EditNoteViewTest(TestCase):
    """
    Tests for the edit_note view.
    """

    def test_edit_note_returns_404_if_note_does_not_exist(self):
        """
        Tests whether edit_note returns 404 if the note
        selected does not exist
        """

        # Request a note that does not exist.
        response = self.client.get("/note/999/edit/")

        # Confirm the request returns a 404 status code.
        self.assertEqual(response.status_code, 404)

    def test_edit_note_displays_correct_note(self):
        """
        Test that the edit page displays the correct
        sticky note selected by the user.
        """

        # Create a sticky note.
        note = StickyNote.objects.create(
            title="My First Note", content="This is my first sticky note."
        )

        # Request the detail page for the selected note.
        response = self.client.get(f"/note/{note.id}/edit/")

        note_from_response = response.context["note"]

        # Check the sticky note selected for editing is the one
        # the user selected.
        self.assertEqual(note_from_response.title, "My First Note")

        # Check the edit note page loaded successfully.
        self.assertEqual(response.status_code, 200)

        # Check the details on the form display the details
        # of the selected sticky note.
        form = response.context["form"]

        self.assertEqual(form.initial["title"], "My First Note")
        self.assertEqual(
            form.initial["content"], "This is my first sticky note."
        )

    def test_edit_note_saves(self):
        """
        Test that the edited note saves to the database.
        """

        # Create a sticky note.
        note = StickyNote.objects.create(
            title="My First Note", content="This is my first sticky note."
        )

        # Submit the form to edit the existing sticky note.
        response = self.client.post(
            f"/note/{note.id}/edit/",
            {"title": "Amended Note.", "content": "Updating the note."},
        )

        # Test that the sticky note changes were saved.
        note = StickyNote.objects.get(title="Amended Note.")

        self.assertEqual(note.title, "Amended Note.")
        self.assertEqual(note.content, "Updating the note.")

        # Confirm existing note amended instead of creating a
        # new note.
        self.assertEqual(StickyNote.objects.count(), 1)

        # Check that the user is redirected to the updated note's detail page.
        self.assertRedirects(response, f"/note/{note.id}/")

    def test_invalid_form_submission(self):
        """
        Test what happens when a sticky note is edited but
        invalid data is submitted.
        """

        # Create a sticky note.
        note = StickyNote.objects.create(
            title="Original note", content="This is the original content."
        )

        # Submit the form to edit the existing sticky note.
        response = self.client.post(
            f"/note/{note.id}/edit/",
            {"title": "", "content": "This is the new content."},
        )

        # Test that the edits made to the sticky note
        # were not saved.
        note = StickyNote.objects.get(title="Original note")

        self.assertEqual(note.title, "Original note")
        self.assertEqual(note.content, "This is the original content.")

        # Check the response statis code is 200.
        self.assertEqual(response.status_code, 200)

        # Check that the edit note template was used.
        self.assertTemplateUsed(response, "notes/edit_note.html")

        # Check that the form contains a validation error for the
        # missing title.
        self.assertTrue(response.context["form"].errors["title"])


class DeleteNoteViewTest(TestCase):
    """
    Tests for the delete_note view.
    """

    def test_delete_note_returns_404_if_note_does_not_exist(self):
        """
        Tests whether delete returns 404 if the note
        selected does not exist
        """

        # Request a note that does not exist.
        response = self.client.get("/note/999/delete/")

        # Confirm the request returns a 404 status code.
        self.assertEqual(response.status_code, 404)

    def test_selected_note_is_removed_from_notes_list(self):
        """
        Tests whether the note selected has been removed
        from the notes list.
        """

        # Create a sticky note.
        note = StickyNote.objects.create(
            title="Delete", content="Can we delete?"
        )

        # Submit the form to delete the existing sticky note.
        response = self.client.post(f"/note/{note.id}/delete/")

        # Confirm the selected sticky note was deleted.
        self.assertEqual(StickyNote.objects.count(), 0)

        # Check that the user is redirected to the notes list.
        self.assertRedirects(response, "/")

    def test_delete_note_displays_confirmation_page(self):
        """
        Test that the delete confirmation page displays
        the correct sticky note selected by the user.
        """
        # Create a sticky note.
        note = StickyNote.objects.create(
            title="Display Test", content="Test delete note displays."
        )

        # Request the delete confirmation page for the selected note.
        response = self.client.get(f"/note/{note.id}/delete/")

        note_from_response = response.context["note"]

        # Check the sticky note selected is the one
        # the user selected.
        self.assertEqual(note_from_response.title, "Display Test")

        # Check the delete confirmation page loaded successfully.
        self.assertEqual(response.status_code, 200)

        # Check the selected sticky note's title is displayed
        # on the confirmation page.
        self.assertContains(response, "Display Test")
        self.assertEqual(StickyNote.objects.count(), 1)
