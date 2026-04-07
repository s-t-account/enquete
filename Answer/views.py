from django.forms import inlineformset_factory
from django.views.generic import TemplateView, FormView
from django.shortcuts import render, redirect, get_object_or_404
from Create.models import Component, Question, QuestionDetail, QuestionChoice
from .models import Answer, AnswerSession
from .forms import AnswerForm, AnswerFormSet

# 回答メインページ
class AnswerMainView(TemplateView):
    template_name = "Answer/answer_main.html"

    # URL の url_token からレコードを取得
    def get_object(self):
        url_token = self.kwargs['url_token']
        question = get_object_or_404(Question, url_token=url_token, user=self.request.user)
        return question

    # HTMLに渡す用
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        url_token = self.kwargs.get("url_token")

        # 質問を1件取得
        question = get_object_or_404(Question, url_token=url_token)

        # 質問に紐づくdetailを取得
        detail_list = QuestionDetail.objects.filter(question=question)

        context["detail_list"] = detail_list
        context["question"] = question

        return context
    
    # 回答のINSERT
    def post(self, request, *args, **kwargs):
        url_token = self.kwargs.get("url_token")
        question = get_object_or_404(Question, url_token=url_token)
        detail_list = QuestionDetail.objects.filter(question=question)

        has_error = False
        errors = {}

        # --- 必須チェック ---
        for detail in detail_list:
            field_name = f"detail_{detail.id}"

            if detail.component.name == "単一選択":
                value = request.POST.get(field_name)

            elif detail.component.name == "複数選択":
                value = request.POST.getlist(field_name)

            elif detail.component.name == "自由記述":
                value = request.POST.get(field_name)

            else:
                value = None

            # 必須チェック
            if detail.required and (not value or value == []):
                errors[detail.id] = "この項目は必須です。"
                has_error = True

        # --- エラーがあれば再表示 ---
        if has_error:
            for detail in detail_list:
                detail.error_message = errors.get(detail.id)

            context = {
                "question": question,
                "detail_list": detail_list,
            }
            return render(request, self.template_name, context)

        #  AnswerSession作成（1回の回答セット）
        session = AnswerSession.objects.create(question=question)

        # --- 保存処理 ---
        for detail in detail_list:
            field_name = f"detail_{detail.id}"

            if detail.component.name == "単一選択":
                selected = request.POST.get(field_name)
                if selected:
                    choice = detail.choices.get(id=selected)
                    Answer.objects.create(
                        session=session,
                        detail=detail,
                        answer=choice.id
                    )

            elif detail.component.name == "複数選択":
                selected_list = request.POST.getlist(field_name)
                print("複数選択 POST:", field_name, selected_list)
                for selected in selected_list:
                    choice = detail.choices.get(id=selected)
                    Answer.objects.create(
                        session=session,
                        detail=detail,
                        answer=choice.id
                    )

            elif detail.component.name == "自由記述":
                text = request.POST.get(field_name)
                Answer.objects.create(
                    session=session,
                    detail=detail,
                    answer=text
                )

        return redirect("Answer:answer_success", url_token=url_token)

class AnswerSuccessView(TemplateView):
    template_name = "Answer/answer_success.html"

        
