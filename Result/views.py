from django.urls import reverse, reverse_lazy
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin

from Create.models import Component, Question, QuestionDetail, QuestionChoice
from Answer.models import Answer, AnswerSession

# ログインしないと入れないページにのみ引数の最初に設定
class ResultMixin(LoginRequiredMixin):
    login_url = reverse_lazy("login")

# 個別回答のページ
class ResultMainView(ResultMixin, TemplateView):
    template_name = "Result/result_main.html"

    # HTMLに渡す用
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        url_token = self.kwargs.get("url_token")
        session_id = self.kwargs.get("session_id")

        # 質問本体
        question = get_object_or_404(Question, url_token=url_token)

        # セッション（回答者1人分）
        session = get_object_or_404(AnswerSession, id=session_id, question=question)

        # 質問に紐づく detail（設問）
        detail_list = QuestionDetail.objects.filter(question=question)

        # detail ごとに choice と answer を紐づける
        for detail in detail_list:
            # 選択肢
            detail.choice_list = QuestionChoice.objects.filter(detail=detail)

            # この session の回答だけを取得
            answers = Answer.objects.filter(session=session, detail=detail)

            # 選択された choice.id のリスト（文字列化しておく）
            detail.selected_ids = [str(ans.answer) for ans in answers]

            # answer.answer には choice.id が入っているので、choice.text に変換する
            for ans in answers:
                # 単一選択 or 複数選択なら choice.id → choice.text に変換
                if ans.detail.component.name in ["単一選択", "複数選択"]:
                    try:
                        choice = detail.choices.get(id=ans.answer)
                        ans.choice_text = choice.text
                    except QuestionChoice.DoesNotExist:
                        ans.choice_text = ans.answer  # 念のため
                else:
                    # 自由記述など
                    ans.choice_text = ans.answer

            detail.answer_list = answers

        context["question"] = question
        context["detail_list"] = detail_list
        context["session"] = session


        # この質問に紐づく全 session を古い順に取得
        all_sessions = AnswerSession.objects.filter(question=question).order_by("created")

        # 現在の session が何番目か（0 始まり → +1 で人間向け番号）
        session_list = list(all_sessions)
        current_index = session_list.index(session)
        current_number = current_index + 1  # 回答1, 回答2...

        # 前後の session を取得
        prev_session = session_list[current_index - 1] if current_index > 0 else None
        next_session = session_list[current_index + 1] if current_index < len(session_list) - 1 else None

        context["current_number"] = current_number
        context["prev_session"] = prev_session
        context["next_session"] = next_session
        context["total_count"] = len(session_list)

        return context

# ダッシュボードのページ
class ResultDashboardView(ResultMixin, TemplateView):
    template_name = "Result/result_dashboard.html"

    # HTMLに渡す用
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        url_token = self.kwargs.get("url_token")
        question = get_object_or_404(Question, url_token=url_token)

        # 全セッション
        sessions = AnswerSession.objects.filter(question=question).order_by("created")
        oldest_session = sessions.first()

        # 設問一覧
        detail_list = QuestionDetail.objects.filter(question=question)

        # グラフ用データをまとめるリスト
        charts = []

        for detail in detail_list:
            choices = QuestionChoice.objects.filter(detail=detail)

            labels = []
            data = []
            text_answers = []

            # 自由記述の場合は回答テキストを集める
            if detail.component.name == "自由記述":
                answers = Answer.objects.filter(detail=detail)
                text_answers = [
                    a.answer for a in answers
                    if a.answer and a.answer.strip() != ""
                ]

            else:
                # 単一選択・複数選択は選択肢ごとに集計
                for choice in choices:
                    labels.append(choice.text)
                    count = Answer.objects.filter(
                        detail=detail,
                        answer=str(choice.id)
                    ).count()
                    data.append(count)

            charts.append({
                "detail_id": detail.id,
                "detail_title": detail.title,
                "detail_description": detail.description,
                "component_name": detail.component.name,
                "labels": labels,
                "data": data,
                "text_answers": text_answers,
            })

        context["question"] = question
        context["oldest_session"] = oldest_session
        context["sessions"] = sessions
        context["charts"] = charts

        return context
