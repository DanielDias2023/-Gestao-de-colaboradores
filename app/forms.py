from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import Colaborador, Documento, EPI


class ColaboradorForm(forms.ModelForm):
    class Meta:
        model = Colaborador
        fields = ['nome', 'cargo', 'data_admissao']


class DocumentoForm(forms.ModelForm):
    arquivo_upload = forms.FileField(required=False, label='Arquivo (upload)')
    arquivo = forms.CharField(required=False, label='URL', widget=forms.URLInput(attrs={'placeholder': 'https://...'}))

    class Meta:
        model = Documento
        fields = ['titulo', 'tipo', 'arquivo', 'arquivo_upload', 'colaborador']
        widgets = {
            'tipo': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        for name, field in self.fields.items():
            css = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = (css + ' form-control').strip()
        self.fields['arquivo'].help_text = 'Opcional. Informe uma URL pública da imagem/documento.'
        self.fields['arquivo_upload'].help_text = 'Opcional. Se enviar um arquivo, a URL será ignorada.'
        
        # Pre-selecionar colaborador do usuário logado
        if user and hasattr(user, 'colaborador'):
            self.fields['colaborador'].initial = user.colaborador
            # Se não é staff, só pode criar documentos para si mesmo
            if not (user.is_staff or user.is_superuser):
                self.fields['colaborador'].disabled = True
                self.fields['colaborador'].widget = forms.HiddenInput()

    def clean(self):
        cleaned = super().clean()
        url = cleaned.get('arquivo')
        upload = cleaned.get('arquivo_upload')
        if not url and not upload:
            raise ValidationError('Informe uma URL ou envie um arquivo.')
        return cleaned


class ColaboradorUserCreateForm(forms.Form):
    # Campos de colaborador
    nome = forms.CharField(max_length=100, label='Nome')
    cargo = forms.CharField(max_length=50, label='Cargo')
    data_admissao = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), label='Data de Admissão')
    # Campos de usuário
    username = forms.CharField(max_length=150, label='Usuário')
    email = forms.EmailField(required=False, label='Email')
    password1 = forms.CharField(widget=forms.PasswordInput, label='Senha')
    password2 = forms.CharField(widget=forms.PasswordInput, label='Confirmar Senha')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Adiciona classes Bootstrap
        for name, field in self.fields.items():
            css = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = (css + ' form-control').strip()

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise ValidationError('Este nome de usuário já está em uso.')
        return username

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password1')
        p2 = cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'As senhas não conferem.')
        return cleaned

    def save(self):
        # Cria User
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            email=self.cleaned_data.get('email') or '',
            password=self.cleaned_data['password1']
        )
        # Cria Colaborador ligado ao usuário
        colaborador = Colaborador.objects.create(
            nome=self.cleaned_data['nome'],
            cargo=self.cleaned_data['cargo'],
            data_admissao=self.cleaned_data['data_admissao'],
            user=user
        )
        return colaborador


class ColaboradorLoginUpdateForm(forms.Form):
    username = forms.CharField(max_length=150, label='Usuário')
    email = forms.EmailField(required=False, label='Email')
    password1 = forms.CharField(widget=forms.PasswordInput, required=False, label='Nova Senha')
    password2 = forms.CharField(widget=forms.PasswordInput, required=False, label='Confirmar Senha')

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user')
        super().__init__(*args, **kwargs)
        self.initial['username'] = self.user.username
        self.initial['email'] = self.user.email
        for name, field in self.fields.items():
            css = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = (css + ' form-control').strip()

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exclude(pk=self.user.pk).exists():
            raise ValidationError('Este nome de usuário já está em uso.')
        return username

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password1')
        p2 = cleaned.get('password2')
        if p1 or p2:
            if not p1 or not p2:
                self.add_error('password2', 'Informe e confirme a nova senha.')
            elif p1 != p2:
                self.add_error('password2', 'As senhas não conferem.')
        return cleaned

    def save(self):
        self.user.username = self.cleaned_data['username']
        self.user.email = self.cleaned_data.get('email') or ''
        if self.cleaned_data.get('password1'):
            self.user.set_password(self.cleaned_data['password1'])
        self.user.save()
        return self.user


class UserCreateForColaboradorForm(forms.Form):
    username = forms.CharField(max_length=150, label='Usuário')
    email = forms.EmailField(required=False, label='Email')
    password1 = forms.CharField(widget=forms.PasswordInput, label='Senha')
    password2 = forms.CharField(widget=forms.PasswordInput, label='Confirmar Senha')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            css = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = (css + ' form-control').strip()

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise ValidationError('Este nome de usuário já está em uso.')
        return username

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password1')
        p2 = cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'As senhas não conferem.')
        return cleaned

    def create_user(self):
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            email=self.cleaned_data.get('email') or '',
            password=self.cleaned_data['password1']
        )
        return user


class EPIForm(forms.ModelForm):
    class Meta:
        model = EPI
        fields = ['colaborador', 'nome_epi', 'data_entrega', 'validade']
        widgets = {
            'data_entrega': forms.DateInput(attrs={'type': 'date'}),
            'validade': forms.DateInput(attrs={'type': 'date'}),
        }

