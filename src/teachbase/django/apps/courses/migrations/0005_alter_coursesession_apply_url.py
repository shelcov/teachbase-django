from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('courses', '0004_remove_courseentity_courses_courseentity_tb_id_type_uniq_and_more'),
    ]

    operations = [
        migrations.AlterField(
            model_name='coursesession',
            name='apply_url',
            field=models.URLField(max_length=510, verbose_name='Apply URL'),
        ),
    ]
