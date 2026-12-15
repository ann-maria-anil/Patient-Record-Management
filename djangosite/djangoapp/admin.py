from django.contrib import admin
from .models import Patient, Visit
@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('name','age','gender','phone','owner')
    search_fields = ('name','phone')
@admin.register(Visit)
class VisitAdmin(admin.ModelAdmin):
    list_display = ('patient','date','status','diagnosis','fee')
    list_filter = ('status','date')
    search_fields = ('patient__name','symptoms')
