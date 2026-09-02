# Rolls back the Leads module: drops the leads and lead_notes tables.

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('pages', '0004_lead_leadnote'),
    ]

    operations = [
        migrations.DeleteModel(name='LeadNote'),
        migrations.DeleteModel(name='Lead'),
    ]
