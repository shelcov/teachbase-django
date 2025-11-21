from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('courses', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='courseentity',
            name='tb_id',
            field=models.IntegerField(db_index=True, editable=False, verbose_name='Teachbase ID'),
        ),
    ]
