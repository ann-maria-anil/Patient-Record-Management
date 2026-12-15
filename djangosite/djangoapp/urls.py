from django.contrib.auth import views as auth
from django.urls import path
from . import views
urlpatterns = [path('',views.home,name='home'),path('patients/',views.patients,name='patients'),path('patients/add/',views.patient_form,name='patient_add'),path('patients/<int:pk>/',views.patient_detail,name='patient_detail'),path('patients/<int:pk>/edit/',views.patient_form,name='patient_edit'),path('patients/<int:pk>/delete/',views.patient_delete,name='patient_delete'),path('register/', views.register, name='register'),path('login/', auth.LoginView.as_view(template_name='login.html'), name='login'),path('logout/', auth.LogoutView.as_view(), name='logout')]


from django.urls import path
from . import views
urlpatterns += [path('patients/<int:pk>/visits/add/',views.visit_form,name='visit_add'),path('patients/<int:pk>/visits/<int:visit_id>/edit/',views.visit_form,name='visit_edit'),path('patients/<int:pk>/visits/<int:visit_id>/delete/',views.visit_delete,name='visit_delete')]
urlpatterns += [path('appointments/', views.appointments, name='appointments')]

urlpatterns += [path('patients/<int:pk>/visits/<int:visit_id>/cancel/', views.cancel_visit, name='visit_cancel'), path('patients/<int:pk>/visits/<int:visit_id>/review/<str:decision>/', views.review_visit, name='visit_review')]
