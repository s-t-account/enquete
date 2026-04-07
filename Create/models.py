import string
import secrets
from django.db import models
from django.contrib.auth.models import User

# Create your models here.

def generate_token():
    chars = string.ascii_letters + string.digits
    return ''.join(secrets.choice(chars) for _ in range(20))

class Component(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(verbose_name="部品機能名", unique=True, max_length=100)

    class Meta:
        verbose_name = "部品機能"
        verbose_name_plural = "部品機能"

    def __str__(self):
        return self.name

class Question(models.Model):
    id = models.BigAutoField(primary_key=True)
    url_token = models.CharField(max_length=20, unique=True, default=generate_token)
    is_draft = models.BooleanField(default=True)
    title = models.CharField(verbose_name="アンケートタイトル", max_length=100)
    description = models.TextField(verbose_name="アンケート説明", blank=True, default="")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="question")

    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "アンケート一覧"
        verbose_name_plural = "アンケート一覧"

    def __str__(self):
        return self.title

class QuestionDetail(models.Model):
    id = models.BigAutoField(primary_key=True)
    title = models.CharField(verbose_name="部品タイトル", max_length=100, blank=True, default="")
    description = models.TextField(verbose_name="部品説明", blank=True, default="")
    required = models.BooleanField(verbose_name="必須項目", default=False)
    order = models.IntegerField(verbose_name="表示順")

    component = models.ForeignKey(Component, on_delete=models.CASCADE, related_name="question_details")
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="details")
    
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)

    # orderの自動入力
    def save(self, *args, **kwargs):
        if self.order is None:
            used_orders = set(
                QuestionDetail.objects.filter(question=self.question)
                .values_list("order", flat=True)
            )

            i = 1
            while i in used_orders:
                i += 1

            self.order = i

        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "アンケート項目詳細"
        verbose_name_plural = "アンケート項目詳細"

        # 同アンケート内でorderの重複禁止
        constraints = [
        models.UniqueConstraint(
            fields=["question", "order"],
            name="unique_question_order"
        )
    ]

    def __str__(self):
        return self.title
    
class QuestionChoice(models.Model):
    id = models.BigAutoField(primary_key=True)
    text = models.CharField(verbose_name="選択肢", max_length=200, blank=True, default="")
    order = models.IntegerField(verbose_name="表示順")

    detail = models.ForeignKey(QuestionDetail,on_delete=models.CASCADE,related_name="choices")

    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)

    # orderの自動入力
    def save(self, *args, **kwargs):
        if self.order is None:
            used_orders = set(
                QuestionChoice.objects.filter(detail=self.detail)
                .values_list("order", flat=True)
            )

            i = 1
            while i in used_orders:
                i += 1

            self.order = i

        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "選択肢"
        verbose_name_plural = "選択肢"

        # 同Detail内でorderの重複禁止
        constraints = [
            models.UniqueConstraint(
                fields=["detail", "order"],
                name="unique_detail_choice_order"
            )
        ]

        ordering = ["order"]

    def __str__(self):
        return self.text

