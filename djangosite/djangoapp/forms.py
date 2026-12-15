from django import forms
from django.utils import timezone
from .models import Patient, Visit

class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['name','age','gender','phone']

class BookingForm(forms.ModelForm):
    class Meta:
        model = Visit
        fields = ['date','symptoms']
        widgets = {'date':forms.DateInput(attrs={'type':'date'},format='%Y-%m-%d'),'symptoms':forms.Textarea(attrs={'rows':4})}
    def clean_date(self):
        date = self.cleaned_data['date']
        if date < timezone.localdate():
            raise forms.ValidationError('Choose today or a future date.')
        return date

class VisitForm(BookingForm):
    class Meta(BookingForm.Meta):
        fields = ['date','symptoms','status','diagnosis','treatment','fee']
    def clean_date(self): return self.cleaned_data['date']
    def clean(self):
        data = super().clean()
        if data.get('status') == 'Completed':
            if data.get('date') and data['date'] > timezone.localdate(): self.add_error('date','A completed visit cannot be in the future.')
            if not data.get('diagnosis'): self.add_error('diagnosis','Enter a diagnosis for completed visits.')
            if data.get('fee') is None: self.add_error('fee','Enter the fee, even if zero.')
        return data
