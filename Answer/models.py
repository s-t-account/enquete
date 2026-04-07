from django.db import models
from Create.models import Question, QuestionDetail

# 回答者の区別
class AnswerSession(models.Model):
    id = models.BigAutoField(primary_key=True)

    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "アンケート回答者"
        verbose_name_plural = "アンケート回答者"

# アンケートの回答
class Answer(models.Model):
    id = models.BigAutoField(primary_key=True)
    answer = models.TextField(verbose_name="回答", blank=True, null=True)

    session = models.ForeignKey(AnswerSession, on_delete=models.CASCADE, related_name="answers")
    detail = models.ForeignKey(QuestionDetail, on_delete=models.CASCADE, related_name="answers")
    
    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "アンケート回答"
        verbose_name_plural = "アンケート回答"

    def __str__(self):
        return self.answer[:20] if self.answer else "(no answer)"

