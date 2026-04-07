from django.views import View
from django.views.generic import TemplateView, FormView
from django.urls import reverse, reverse_lazy
from django.contrib import messages
from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Component, Question, QuestionDetail, QuestionChoice
from Answer.models import AnswerSession
from .forms import QuestionForm, QuestionDetailFormSet, QuestionChoiceFormSet

# ログインしないと入れないページにのみ引数の最初に設定
class CreateMixin(LoginRequiredMixin):
    login_url = reverse_lazy("login")

# 管理メインページ
class CreateMainView(TemplateView):
    template_name = "Create/create_main.html"

    # HTMLに渡す用
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        if self.request.user.is_authenticated:
            context['question_list'] = \
                Question.objects.filter(user=self.request.user)
            # .prefetch_related("questiondetail_set")
        else:
            context['question_list'] = Question.objects.none() 

        # 最古の session を取得
        for q in context['question_list']:
            q.oldest_session = AnswerSession.objects.filter(
                question=q
            ).order_by("created").first()

        return context
    
# 新規作成時のレコード作成用
class CreateNewQuestionView(CreateMixin, View):
    def get(self, request, *args, **kwargs):
        # 空レコードを作成
        question = Question.objects.create(user=request.user)
        # edit画面へリダイレクト
        return redirect("Create:create_edit", url_token=question.url_token)

# 編集ページ
class CreateEditView(CreateMixin, FormView):
    template_name = "Create/create_edit.html"
    form_class = QuestionForm

    # URL の url_token からレコードを取得
    def get_object(self):
        url_token = self.kwargs['url_token']
        question = get_object_or_404(Question, url_token=url_token, user=self.request.user)
        return question

    # HTMLに渡す用
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        question = self.get_object()
        if self.request.method == 'POST':
            detail_formset = QuestionDetailFormSet(self.request.POST, instance=question)
        else:
            detail_formset = QuestionDetailFormSet(instance=question)
        detail_and_choices = []
        for detail_form in detail_formset.forms:
            detail_instance = detail_form.instance
            prefix = f'choice-{detail_form.prefix}'
            if self.request.method == 'POST':
                choice_formset = QuestionChoiceFormSet(
                    self.request.POST,
                    instance=detail_instance,
                    prefix=prefix
                )
            else:
                choice_formset = QuestionChoiceFormSet(
                    instance=detail_instance,
                    prefix=prefix
                )
            detail_and_choices.append((detail_form, choice_formset))
        
        context['question'] = question
        context['detail_formset'] = detail_formset
        context['detail_and_choices'] = detail_and_choices

        return context
    
    # 既にデータがある場合表示させる
    def get_form(self, form_class=None):
        question = self.get_object()  # URLからQuestionを取得
        return QuestionForm(instance=question)
    
    # 質問、項目、選択肢のUPDATE
    def post(self, request, *args, **kwargs):
        question = self.get_object()

        # Question
        form = QuestionForm(request.POST, instance=question)
        form.instance.user = request.user
        form.instance.is_draft = False

        # Detail
        detail_formset = QuestionDetailFormSet(request.POST, instance=question)

        # Choice
        for detail_form in detail_formset.forms:
            detail = detail_form.instance
            prefix = f'choice-{detail_form.prefix}'
            choice_formset = QuestionChoiceFormSet(
                request.POST,
                instance=detail,
                prefix=prefix
            )

        # 保存処理
        if form.is_valid() and detail_formset.is_valid():
            question = form.save()
            detail_formset.save()

            for detail_form in detail_formset.forms:
                detail = detail_form.instance
                prefix = f'choice-{detail_form.prefix}'
                choice_formset = QuestionChoiceFormSet(
                    request.POST,
                    instance=detail,
                    prefix=prefix
                )

                if choice_formset.is_valid():
                    choice_formset.save()
                else:
                    print("Choice errors:", choice_formset.errors)

            return self.form_valid(form)

        return self.form_invalid(form)

        
    # 保存成功後の遷移先
    def get_success_url(self):
        # 保存後に同じ question の編集画面に戻る
        question = self.get_object()
        return reverse_lazy("Create:create_edit", kwargs={"url_token": question.url_token})

    # # 保存成功時のメッセージ
    # def form_valid(self, form):
    #     messages.success(self.request, "保存しました")
    #     return super().form_valid(form)

    # # 保存失敗時のメッセージ
    # def form_invalid(self, form):
    #     messages.error(self.request, "保存できませんでした")
    #     return super().form_invalid(form)

# アンケートパーツのINSERT
class CreateDetailAddView(CreateMixin, View):

    def post(self, request, url_token, component_name, *args, **kwargs):
        question = get_object_or_404(Question, url_token=url_token)
        component = get_object_or_404(Component, name=component_name)

        QuestionDetail.objects.create(
            question=question,
            component=component,
            title="",
            description="",
            order=None
        )

        return redirect('Create:create_edit', url_token=question.url_token)

# 選択肢のINSERT
class CreateChoiceAddView(CreateMixin, View):

    def post(self, request, url_token, detail_id, *args, **kwargs):
        detail = get_object_or_404(
            QuestionDetail,
            id=detail_id,
            question__url_token=url_token
        )

        QuestionChoice.objects.create(
            detail=detail,
            text="",
            order=None
        )

        return redirect('Create:create_edit', url_token=detail.question.url_token)
    
# 質問全体のDELETE
class CreateQuestionDeleteView(CreateMixin, View):

    def post(self, request, url_token, *args, **kwargs):
        question = get_object_or_404(
            Question,
            url_token=url_token
        )

        question.delete()

        return redirect('Create:create_main')
    
# アンケートパーツのDELETE
class CreateDetailDeleteView(CreateMixin, View):

    def post(self, request, url_token, detail_id, *args, **kwargs):
        detail = get_object_or_404(
            QuestionDetail,
            id=detail_id,
            question__url_token=url_token
        )

        detail.delete()

        return redirect('Create:create_edit', url_token=url_token)

# 選択肢のDELETE
class CreateChoiceDeleteView(CreateMixin, View):

    def post(self, request, url_token, choice_id, *args, **kwargs):
        choice = get_object_or_404(
            QuestionChoice,
            id=choice_id,
            detail__question__url_token=url_token
        )

        choice.delete()

        return redirect('Create:create_edit', url_token=url_token)