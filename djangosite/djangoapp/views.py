from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.core.exceptions import PermissionDenied
from django.db.models import Q, Sum
from django.contrib import messages
from django.utils import timezone
from django.views.decorators.http import require_POST
from .models import Patient, Visit
from .forms import PatientForm, VisitForm, BookingForm

def allowed_patients(user):
    return Patient.objects.all() if user.is_staff else Patient.objects.filter(owner=user)

def patient_for(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    if not request.user.is_staff and patient.owner_id != request.user.id: raise PermissionDenied
    return patient

def home(request):
    context = {}
    if request.user.is_authenticated:
        patients = allowed_patients(request.user)
        visits = Visit.objects.filter(patient__in=patients)
        upcoming = visits.filter(status__in=['Pending','Confirmed'],date__gte=timezone.localdate()).order_by('date','pk')
        context = {'patient_count':patients.count(),'visit_count':visits.filter(status='Completed').count(),'upcoming_count':upcoming.count(), 'next_visit':upcoming.first(), 'profile':patients.first(), 'pending_count':visits.filter(status='Pending').count(), 'total_fee':visits.filter(status='Completed').aggregate(total=Sum('fee'))['total'] or 0,'upcoming':upcoming.select_related('patient')[:5]}
    return render(request,'home.html',context)

@login_required
def patients(request):
    records = allowed_patients(request.user).order_by('name')
    q = request.GET.get('q','').strip()
    gender = request.GET.get('gender','')
    if q: records = records.filter(Q(name__icontains=q)|Q(phone__icontains=q))
    if gender in ['Male','Female','Other']: records = records.filter(gender=gender)
    return render(request,'patients.html',{'patients':records,'q':q,'gender':gender})

@login_required
def patient_detail(request, pk):
    patient = patient_for(request,pk)
    visits = patient.visits.all()
    completed = visits.filter(status='Completed')
    upcoming = visits.filter(status__in=['Pending','Confirmed'],date__gte=timezone.localdate()).order_by('date','pk').first()
    return render(request,'detail.html',{'patient':patient,'visits':visits.order_by('-date','-pk'),'completed_count':completed.count(),'next_visit':upcoming,'total_fee':completed.aggregate(total=Sum('fee'))['total'] or 0})

@login_required
def patient_form(request, pk=None):
    patient = patient_for(request,pk) if pk is not None else None
    form = PatientForm(request.POST if request.method=='POST' else None, instance=patient)
    if request.method == 'POST' and form.is_valid():
        obj = form.save(commit=False)
        if patient is None: obj.owner = request.user
        obj.save()
        messages.success(request,'Patient saved.')
        return redirect('patient_detail',pk=obj.pk)
    return render(request,'form.html',{'form':form,'title':'Edit patient' if patient else 'Add patient'})

@login_required
def patient_delete(request,pk):
    if not request.user.is_staff: raise PermissionDenied
    patient = get_object_or_404(Patient,pk=pk)
    if request.method == 'POST':
        patient.delete()
        messages.success(request,'Patient and related visits deleted.')
        return redirect('patients')
    return render(request,'confirm.html',{'object':patient,'warning':'All related appointments and visits will also be deleted.'})

def register(request):
    if request.user.is_authenticated: return redirect('home')
    form = UserCreationForm(request.POST if request.method=='POST' else None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.save())
        return redirect('home')
    return render(request,'form.html',{'form':form,'title':'Create your account'})

@login_required
def visit_form(request,pk,visit_id=None):
    patient = patient_for(request,pk)
    visit = get_object_or_404(Visit,pk=visit_id,patient=patient) if visit_id is not None else None
    if not request.user.is_staff and visit and visit.status != 'Pending': raise PermissionDenied
    form_class = VisitForm if request.user.is_staff else BookingForm
    form = form_class(request.POST if request.method=='POST' else None,instance=visit)
    if request.method == 'POST' and form.is_valid():
        obj = form.save(commit=False)
        obj.patient = patient
        obj.save()
        messages.success(request,'Appointment saved.' if not request.user.is_staff else 'Visit record saved.')
        return redirect('patient_detail',pk=pk)
    return render(request,'form.html',{'form':form,'title':'Manage visit' if request.user.is_staff else 'Request an appointment','subtitle':patient.name})

@login_required
def visit_delete(request,pk,visit_id):
    if not request.user.is_staff: raise PermissionDenied
    visit = get_object_or_404(Visit,pk=visit_id,patient_id=pk)
    if request.method == 'POST':
        visit.delete()
        messages.success(request,'Visit deleted.')
        return redirect('patient_detail',pk=pk)
    return render(request,'confirm.html',{'object':visit})

@login_required
def appointments(request):
    visits = Visit.objects.filter(patient__in=allowed_patients(request.user)).select_related('patient').order_by('-date','-pk')
    status = request.GET.get('status','')
    q = request.GET.get('q','').strip()
    if status in ['Pending','Confirmed','Completed','Cancelled','Rejected']: visits = visits.filter(status=status)
    if q: visits = visits.filter(Q(patient__name__icontains=q)|Q(symptoms__icontains=q))
    return render(request,'appointments.html',{'visits':visits,'status':status,'q':q})

@login_required
@require_POST
def cancel_visit(request, pk, visit_id):
    patient = patient_for(request, pk)
    if request.user.is_staff: raise PermissionDenied
    updated = Visit.objects.filter(pk=visit_id, patient=patient, status='Pending').update(status='Cancelled')
    if not updated: raise PermissionDenied
    messages.success(request, 'Appointment cancelled.')
    return redirect('patient_detail', pk=pk)

@login_required
@require_POST
def review_visit(request, pk, visit_id, decision):
    if not request.user.is_staff: raise PermissionDenied
    if decision not in ('approve', 'reject'): raise PermissionDenied
    updated = Visit.objects.filter(pk=visit_id, patient_id=pk, status='Pending').update(status='Confirmed' if decision == 'approve' else 'Rejected')
    if not updated: raise PermissionDenied
    messages.success(request, 'Appointment updated.')
    return redirect('appointments')
