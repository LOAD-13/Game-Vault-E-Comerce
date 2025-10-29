from django import forms
from .models import Review

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'titulo', 'contenido']
        widgets = {
            'rating': forms.NumberInput(attrs={'min':1, 'max':5, 'class':'input-field'}),
            'titulo': forms.TextInput(attrs={'class':'input-field'}),
            'contenido': forms.Textarea(attrs={'class':'input-field', 'rows':4}),
        }
        labels = {
            'rating': 'Calificación (1-5)',
            'titulo': 'Título de la review',
            'contenido': 'Contenido',
        }
