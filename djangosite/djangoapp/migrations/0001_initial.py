from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import django.core.validators

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name='Patient', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('name', models.CharField(max_length=100)),
            ('age', models.PositiveIntegerField(validators=[django.core.validators.MaxValueValidator(120)])),
            ('gender', models.CharField(max_length=12, choices=[('Male','Male'),('Female','Female'),('Other','Other')])),
            ('phone', models.CharField(max_length=10, validators=[django.core.validators.RegexValidator(r'^\d{10}$','Enter a 10-digit phone number.')])),
            ('owner', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='patients', to=settings.AUTH_USER_MODEL)),
        ]),
        migrations.CreateModel(name='Visit', fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('date', models.DateField(verbose_name='Appointment date')),
            ('symptoms', models.TextField()),
            ('status', models.CharField(max_length=12, choices=[('Pending','Pending'),('Confirmed','Confirmed'),('Completed','Completed'),('Cancelled','Cancelled')], default='Pending')),
            ('diagnosis', models.CharField(max_length=200, blank=True)),
            ('treatment', models.TextField(blank=True)),
            ('fee', models.DecimalField(max_digits=9, decimal_places=2, null=True, blank=True, validators=[django.core.validators.MinValueValidator(0)])),
            ('patient', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='visits', to='djangoapp.patient')),
        ]),
    ]
