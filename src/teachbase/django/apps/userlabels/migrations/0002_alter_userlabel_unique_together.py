from django.conf import settings
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('labels', '0001_initial'),
        ('userlabels', '0001_initial'),
    ]

    operations = [
        migrations.AlterUniqueTogether(
            name='userlabel',
            unique_together={('user', 'label')},
        ),
    ]
