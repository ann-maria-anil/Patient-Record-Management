from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator, RegexValidator

class Patient(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='patients')
    name = models.CharField(max_length=100)
    age = models.PositiveIntegerField(validators=[MaxValueValidator(120)])
    gender = models.CharField(max_length=12, choices=[(x,x) for x in ['Male','Female','Other']])
    phone = models.CharField(max_length=10, validators=[RegexValidator(r'^\d{10}$','Enter a 10-digit phone number.')])
    def __str__(self): return self.name

class Visit(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='visits')
    date = models.DateField(verbose_name='Appointment date')
    symptoms = models.TextField()
    status = models.CharField(max_length=12, choices=[(x,x) for x in ['Pending','Confirmed','Completed','Cancelled','Rejected']], default='Pending')
    diagnosis = models.CharField(max_length=200, blank=True)
    treatment = models.TextField(blank=True, verbose_name="Prescription / treatment")
    fee = models.DecimalField(max_digits=9, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    def __str__(self): return f'{self.patient} - {self.date}'
