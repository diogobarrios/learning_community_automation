from django.contrib import admin
from .models import Question

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = [field.name for field in Question._meta.fields]
    search_fields = ('title', 'author', 'topic')
    list_filter = ('published_date', 'topic', 'replied')

