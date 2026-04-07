from django.contrib import admin
from .models import Answer, AnswerSession

admin.site.register(AnswerSession)
admin.site.register(Answer)

class AnswerSessionAdmin(admin.ModelAdmin):
    list_display = ('id')

class AnswerAdmin(admin.ModelAdmin):
    list_display = ('id','answer')

