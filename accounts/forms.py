from django import forms
from django.contrib.auth.forms import AuthenticationForm, SetPasswordForm, UserCreationForm

from .models import User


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


class LoginForm(BootstrapFormMixin, AuthenticationForm):
    """Modulo di accesso di Django, con la grafica di Bootstrap."""


class UserCreateForm(BootstrapFormMixin, UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email", "role")


class UserUpdateForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ["first_name", "last_name", "email", "role", "is_active"]

    def __init__(self, *args, is_self=False, **kwargs):
        super().__init__(*args, **kwargs)
        if is_self:
            del self.fields["role"]
            del self.fields["is_active"]


class UserPasswordForm(BootstrapFormMixin, SetPasswordForm):
    """Reimpostazione della password di un utente da parte dell'amministratore."""
