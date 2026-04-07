from django import forms
from django.forms import inlineformset_factory
from .models import Question, QuestionDetail, QuestionChoice


class QuestionForm(forms.ModelForm):

    class Meta:
        model = Question
        fields = ["title", "description"]

        widgets = {
            "title": forms.TextInput(attrs={'class': 'form-control', 'style': 'height: 60px; font-size: 20px;'}),
            "description": forms.TextInput(attrs={'class': 'form-control'}),
        }

class QuestionDetailForm(forms.ModelForm):
    
    class Meta:
        model = QuestionDetail
        fields = ["title", "description", "required", "order"]

        widgets = {
            "title": forms.TextInput(attrs={'class': 'form-control'}),
            "description": forms.TextInput(attrs={'class': 'form-control'}),
            "order": forms.HiddenInput(),
        }

class QuestionChoiceForm(forms.ModelForm):

    class Meta:
        model = QuestionChoice
        fields = ["text", "order"]

        widgets = {
            "text": forms.TextInput(attrs={'class': 'form-control'}),
            "order": forms.HiddenInput(),
        }

# QuestionDetail 用フォームセット
QuestionDetailFormSet = inlineformset_factory(
    parent_model=Question,
    model=QuestionDetail,
    form=QuestionDetailForm,
    extra=0,          # 初期フォーム件数
    can_delete=True   # 削除チェックボックスを表示
)

# QuestionChoice 用フォームセット
QuestionChoiceFormSet = inlineformset_factory(
    parent_model=QuestionDetail,
    model=QuestionChoice,
    form=QuestionChoiceForm,
    extra=0,
    can_delete=True
)

