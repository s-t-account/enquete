from django.contrib import admin
from .models import Component, Question, QuestionDetail, QuestionChoice

admin.site.register(Component)
admin.site.register(Question)
admin.site.register(QuestionDetail)
admin.site.register(QuestionChoice)

class ComponentAdmin(admin.ModelAdmin):
    list_display = ('id','name')

class QuestionAdmin(admin.ModelAdmin):
    list_display = ('id','title')

class QuestionDetailAdmin(admin.ModelAdmin):
    list_display = ('id','title')

class QuestionChoiceAdmin(admin.ModelAdmin):
    list_display = ('id','text')
