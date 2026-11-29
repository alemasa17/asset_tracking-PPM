from django import forms
from django.contrib.auth.forms import SetPasswordForm, UserCreationForm

from .models import User


# Stessa idea di assets/forms.py: aggiunge le classi grafiche di Bootstrap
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


# Creazione: nome utente, dati personali, ruolo e password (due volte)
class UserCreateForm(BootstrapFormMixin, UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email", "role")


# Modifica: chi modifica se stesso non può cambiarsi ruolo né disattivarsi
class UserUpdateForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email", "role", "is_active"]

    def __init__(self, *args, is_self=False, **kwargs):
        super().__init__(*args, **kwargs)
        if is_self:
            del self.fields["role"]
            del self.fields["is_active"]


# Reimpostazione della password da parte dell'amministratore
class UserPasswordForm(BootstrapFormMixin, SetPasswordForm):
    pass