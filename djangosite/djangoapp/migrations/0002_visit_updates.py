from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [('djangoapp', '0001_initial')]
    operations = [
        migrations.AlterField(model_name='visit', name='status', field=models.CharField(max_length=12, choices=[(x,x) for x in ['Pending','Confirmed','Completed','Cancelled','Rejected']], default='Pending')),
        migrations.AlterField(model_name='visit', name='treatment', field=models.TextField(blank=True, verbose_name='Prescription / treatment')),
    ]
