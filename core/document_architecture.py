from decimal import Decimal

from django import forms
from django.db import models


class DocumentArchitecture(models.TextChoices):
    NON_SECTIONED = "non_sectioned", "Non Sectioned"
    SECTIONED = "sectioned", "Sectioned"


class DocumentArchitectureForm(forms.ModelForm):
    document_architecture = forms.ChoiceField(
        choices=DocumentArchitecture.choices,
        initial=DocumentArchitecture.NON_SECTIONED,
        required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    def clean_document_architecture(self):
        return self.cleaned_data["document_architecture"] or self.instance.document_architecture


def document_item_groups(document, amount_field):
    items = document.items.all()
    if document.document_architecture != DocumentArchitecture.SECTIONED:
        return [{"items": items}]

    sections = {}
    for item in sorted(items, key=lambda item: item.pk):
        sections.setdefault(item.section_name, []).append(item)

    groups = []
    for index, (name, section_items) in enumerate(sections.items(), start=1):
        letters = ""
        while index:
            index, remainder = divmod(index - 1, 26)
            letters = chr(ord("A") + remainder) + letters
        groups.append({
            "heading": f"Section {letters} – {name or 'Unsectioned items'}",
            "items": section_items,
            "subtotal": sum((getattr(item, amount_field) for item in section_items), Decimal("0.00")),
        })
    return groups or [{"items": []}]
