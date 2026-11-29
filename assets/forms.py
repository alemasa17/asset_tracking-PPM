from django import forms

from .models import Asset, Category, Location


class BootstrapFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                css = "form-check-input"
            elif isinstance(field.widget, forms.Select):
                css = "form-select"
            else:
                css = "form-control"
            field.widget.attrs["class"] = css


class AssetCreateForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Asset
        fields = ["name", "inventory_code", "description", "category", "location", "purchase_date"]
        widgets = {
            "purchase_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "description": forms.Textarea(attrs={"rows": 3}),
        }


class AssetUpdateForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Asset
        fields = ["name", "inventory_code", "description", "category", "purchase_date"]
        widgets = AssetCreateForm.Meta.widgets


class AssetMoveForm(BootstrapFormMixin, forms.Form):
    location = forms.ModelChoiceField(queryset=Location.objects.all(), label="Nuovo luogo")
    note = forms.CharField(label="Nota", max_length=255, required=False)

    def __init__(self, *args, asset, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["location"].queryset = Location.objects.exclude(pk=asset.location_id)


class AssetFilterForm(BootstrapFormMixin, forms.Form):
    q = forms.CharField(
        label="Cerca",
        required=False,
        widget=forms.TextInput(attrs={"placeholder": "Nome, codice o descrizione"}),
    )
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=False,
        empty_label="Tutte le categorie",
        label="Categoria",
    )
    location = forms.ModelChoiceField(
        queryset=Location.objects.all(),
        required=False,
        empty_label="Tutti i luoghi",
        label="Luogo",
    )
    status = forms.ChoiceField(
        choices=[("", "Tutti gli stati")] + Asset.Status.choices,
        required=False,
        label="Stato",
    )
    mine = forms.BooleanField(required=False, label="Solo i miei")


class CategoryForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name"]


class LocationForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Location
        fields = ["name", "description"]
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}
