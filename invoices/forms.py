from django import forms
from django.forms import inlineformset_factory

from customers.models import Customer
from products.models import Product

from .models import (
Invoice,
InvoiceItem,
)
from django import forms
from django.forms import inlineformset_factory

from customers.models import Customer
from products.models import Product

from .models import *
from quotations.models import *
from core.widgets import IntegerDisplay
from core.document_architecture import DocumentArchitectureForm

class InvoiceForm(DocumentArchitectureForm):

    terms_conditions = forms.MultipleChoiceField(
        label="Terms & Conditions",
        required=False,
        widget=forms.CheckboxSelectMultiple,
    )

    customer_text = forms.CharField(
        required=False,
    )

    class Meta:

        model = Invoice

        fields = [
            "invoice_date",
            "due_date",
            "discount_amount",            
            "notes",
            "terms_conditions",
            "invoice_type",
            "document_architecture",
            "title",
        ]

        widgets = {

            "invoice_date": forms.DateInput(
                attrs={
                    "class": "form-control flatpickr",
                    "autocomplete": "off",
                    "placeholder": (
                        "Click to select invoice date"
                    ),
                }
            ),

            "due_date": forms.DateInput(
                attrs={
                    "class": "form-control flatpickr",
                    "autocomplete": "off",
                    "placeholder": (
                        "Click to select due date"
                    ),
                }
            ),

            "discount_amount": IntegerDisplay(
                attrs={
                    "class": "form-control text-end no-spinner",
                    
                }
            ),

            "notes": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                }
            ),

            "invoice_type": forms.Select(
                attrs={
                    "class": "form-select",
                }
            ),
            "title": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": (
                        "Enter invoice title"
                    ),
                }
            ),

        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        # Store selected wording on the invoice so conversion preserves it.
        saved_terms = (self.instance.terms_conditions or "").splitlines()
        available_terms = list(PaymentTerm.objects.values_list("term", flat=True))
        choices = list(dict.fromkeys(available_terms + saved_terms))
        self.fields["terms_conditions"].choices = [(term, term) for term in choices if term]
        self.initial["terms_conditions"] = saved_terms

        self.fields[
            "customer_text"
        ].widget = forms.Select(
            attrs={
                "class": (
                    "form-select choices-tags"
                ),
            }
        )

        self.fields[
            "customer_text"
        ].widget.choices = [

            (
                "",
                "Select Customer",
            )

        ] + [

            (
                str(customer.id),
                customer.customer_name,
            )

            for customer in Customer.objects.all()

        ]

        if (
            self.instance.pk
            and self.instance.customer
        ):

            self.initial[
                "customer_text"
            ] = str(
                self.instance.customer.id
            )

    # =========================================
    # VALIDATE CUSTOMER
    # =========================================

    def clean_terms_conditions(self):
        return "\n".join(self.cleaned_data["terms_conditions"])

    def clean_customer_text(self):

        customer_text = (
            self.cleaned_data.get(
                "customer_text"
            )
            or ""
        ).strip()

        if not customer_text:

            raise forms.ValidationError(
                "Please select or enter a customer."
            )

        return customer_text

class InvoiceItemImageInput(forms.ClearableFileInput):
    template_name = "invoices/widgets/item_image_input.html"


class InvoiceItemForm(forms.ModelForm):

    class Meta:

        model = InvoiceItem

        fields = [
            "product",
            "description",
            "image",
            "section_name",
            "quantity",
            "unit_price",
        ]

        widgets = {

            "section_name": forms.HiddenInput(),
            "image": InvoiceItemImageInput(
                attrs={"class": "form-control form-control-sm", "accept": "image/*"}
            ),
            "product": forms.Select(
                attrs={
                    "class": "form-select",
                }
            ),

            "description": forms.TextInput(
                attrs={
                    "class": (
                        "form-control "
                        "form-control-sm"
                    ),
                    "placeholder": (
                        "Or type custom item"
                    ),
                }
            ),

            "quantity": IntegerDisplay(
                attrs={
                    "class": (
                        "form-control "
                        "text-end "
                        "form-control-sm"
                    ),
                    "step": "1",
                    "min": "1",
                }
            ),

            "unit_price": IntegerDisplay(
                attrs={
                    "class": (
                        "form-control no-spinner"
                        "text-end "
                        "form-control-sm"
                    ),                    
                }
            ),

        }

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields["product"].required = False

        self.fields["description"].required = False

        self.fields["product"].empty_label = (
            "Select Product"
        )

        if "DELETE" in self.fields:

            self.fields[
                "DELETE"
            ].widget.attrs.update(
                {
                    "class": "form-check-input",
                }
            )

    # =========================================
    # VALIDATE ITEM SOURCE
    # =========================================

    def clean(self):

        cleaned_data = super().clean()

        product = cleaned_data.get(
            "product"
        )

        description = (
            cleaned_data.get("description")
            or ""
        ).strip()

        delete = cleaned_data.get(
            "DELETE"
        )

        # =========================================
        # IGNORE DELETED ROW
        # =========================================

        if delete:

            return cleaned_data

        # =========================================
        # EMPTY FORMSET ROW
        # =========================================

        if (
            not product
            and not description
        ):

            return cleaned_data

        # =========================================
        # PRODUCT AND DESCRIPTION NOT ALLOWED
        # =========================================

        if product and description:

            raise forms.ValidationError(
                (
                    "Select a product or enter a "
                    "custom item description. "
                    "You cannot use both."
                )
            )

        return cleaned_data

InvoiceItemFormSet = inlineformset_factory(
Invoice,
InvoiceItem,
form=InvoiceItemForm,
extra=1,
can_delete=True
)
