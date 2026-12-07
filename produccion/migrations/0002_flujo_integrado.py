import django.db.models.deletion
import django.utils.timezone
import django_mongodb_backend.fields
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('produccion', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='variedadflor',
            name='humedad_optima',
            field=models.FloatField(default=70.0),
        ),
        migrations.AddField(
            model_name='ciclocultivo',
            name='id_transaccion_siembra',
            field=models.CharField(blank=True, default='', max_length=100),
        ),
        migrations.AddField(
            model_name='ciclocultivo',
            name='fecha_cosecha',
            field=models.DateField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='ciclocultivo',
            name='cantidad_tallos_cosechados',
            field=models.IntegerField(default=0),
        ),
        migrations.AddField(
            model_name='ciclocultivo',
            name='id_transaccion_cosecha',
            field=models.CharField(blank=True, default='', max_length=100),
        ),
        migrations.AddField(
            model_name='controlcalidad',
            name='forma',
            field=models.CharField(default='Recta', max_length=50),
        ),
        migrations.AddField(
            model_name='controlcalidad',
            name='motivo_rechazo',
            field=models.CharField(blank=True, default='', max_length=250),
        ),
        migrations.AddField(
            model_name='controlcalidad',
            name='fecha',
            field=models.DateTimeField(default=django.utils.timezone.now),
        ),
        migrations.CreateModel(
            name='RegistroRiego',
            fields=[
                ('id', django_mongodb_backend.fields.ObjectIdAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('fecha', models.DateField(default=django.utils.timezone.localdate)),
                ('litros', models.FloatField()),
                ('humedad_medida', models.FloatField()),
                ('ciclo', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='produccion.ciclocultivo')),
            ],
        ),
    ]
