from django import forms
from django.forms import inlineformset_factory
from Create.models import QuestionDetail
from .models import Answer

class AnswerForm(forms.ModelForm):
    
    class Meta:
        model = Answer
        fields = ["answer"]

        widgets = {
            "answer": forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'ここに回答を入力してください'
            }),
        }

# Answer 用フォームセット
AnswerFormSet = inlineformset_factory(
    parent_model=QuestionDetail,
    model=Answer,
    form=AnswerForm,
    extra=1,           # 初期フォーム件数
    can_delete=False   # 削除チェックボックスを表示
)

