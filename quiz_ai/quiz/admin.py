from django.contrib import admin
from .models import Quiz, Question, Choice

class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 4
    fields = ['text', 'is_correct']

class QuestionInline(admin.TabularInline):
    model = Question
    extra = 2
    fields = ['text']

@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ['title', 'category', 'duration_minutes', 'created_by', 'created_at', 'question_count']
    search_fields = ['title', 'description', 'category']
    list_filter = ['category', 'created_at', 'created_by']
    inlines = [QuestionInline]
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('title', 'description', 'category')
        }),
        ('Configuración', {
            'fields': ('duration_minutes',)
        }),
        ('Metadatos', {
            'fields': ('created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def question_count(self, obj):
        return obj.questions.count()
    question_count.short_description = 'Preguntas'

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['text_preview', 'quiz', 'created_at', 'choice_count']
    list_filter = ['quiz', 'created_at']
    search_fields = ['text']
    inlines = [ChoiceInline]
    readonly_fields = ['created_at']
    
    def text_preview(self, obj):
        return obj.text[:50] + "..." if len(obj.text) > 50 else obj.text
    text_preview.short_description = 'Pregunta'
    
    def choice_count(self, obj):
        return obj.choices.count()
    choice_count.short_description = 'Opciones'

@admin.register(Choice)
class ChoiceAdmin(admin.ModelAdmin):
    list_display = ['text', 'question_preview', 'is_correct']
    list_filter = ['is_correct']
    search_fields = ['text']
    
    def question_preview(self, obj):
        return obj.question.text[:30] + "..." if len(obj.question.text) > 30 else obj.question.text
    question_preview.short_description = 'Pregunta'