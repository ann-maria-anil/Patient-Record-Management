from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Patient, Visit
from datetime import date

class PermissionsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='user1')
        self.other = User.objects.create_user(username='user2')
        self.admin = User.objects.create_user(username='admin1',is_staff=True)
        self.patient = Patient.objects.create(owner=self.user,name='Demo Patient',age=30,gender='Other',phone='0000000000')
    def test_anonymous_redirect(self):
        self.assertEqual(self.client.get(reverse('patients')).status_code,302)
    def test_other_user_denied(self):
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse('patient_detail',args=[self.patient.pk])).status_code,403)
        self.assertEqual(self.client.get(reverse('patient_edit',args=[self.patient.pk])).status_code,403)
    def test_owner_cannot_delete(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.post(reverse('patient_delete',args=[self.patient.pk])).status_code,403)
    def test_admin_can_delete(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.post(reverse('patient_delete',args=[self.patient.pk])).status_code,302)
        self.assertFalse(Patient.objects.filter(pk=self.patient.pk).exists())

    def test_visit_permissions(self):
        visit = Visit.objects.create(patient=self.patient, date=date.today(), diagnosis='Demo', treatment='Demo')
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(reverse('visit_edit', args=[self.patient.pk, visit.pk])).status_code, 403)
        self.client.force_login(self.user)
        self.assertEqual(self.client.post(reverse('visit_delete', args=[self.patient.pk, visit.pk])).status_code, 403)
        self.client.force_login(self.admin)
        self.assertEqual(self.client.post(reverse('visit_delete', args=[self.patient.pk, visit.pk])).status_code, 302)
        self.assertFalse(Visit.objects.filter(pk=visit.pk).exists())

    def test_user_cannot_set_clinical_fields(self):
        from django.utils import timezone
        self.client.force_login(self.user)
        response = self.client.post(reverse('visit_add',args=[self.patient.pk]), {'date':timezone.localdate().isoformat(),'symptoms':'Demo symptoms','diagnosis':'Injected','fee':'10','status':'Completed'})
        self.assertEqual(response.status_code,302)
        visit = Visit.objects.get(patient=self.patient)
        self.assertEqual(visit.status,'Pending')
        self.assertEqual(visit.diagnosis,'')
        self.assertIsNone(visit.fee)
        visit.status='Confirmed'
        visit.save()
        self.assertEqual(self.client.get(reverse('visit_edit',args=[self.patient.pk,visit.pk])).status_code,403)

    def test_cancel_and_review(self):
        visit = Visit.objects.create(patient=self.patient, date=date.today(), symptoms='Demo')
        cancel = reverse('visit_cancel', args=[self.patient.pk, visit.pk])
        review = reverse('visit_review', args=[self.patient.pk, visit.pk, 'reject'])
        self.client.force_login(self.other)
        self.assertEqual(self.client.post(cancel).status_code, 403)
        self.client.force_login(self.user)
        self.assertEqual(self.client.post(review).status_code, 403)
        self.assertEqual(self.client.get(cancel).status_code, 405)
        self.assertEqual(self.client.post(cancel).status_code, 302)
        visit.refresh_from_db()
        self.assertEqual(visit.status, 'Cancelled')
        visit.status = 'Pending'
        visit.save()
        self.client.force_login(self.admin)
        self.assertEqual(self.client.post(review).status_code, 302)
        visit.refresh_from_db()
        self.assertEqual(visit.status, 'Rejected')
