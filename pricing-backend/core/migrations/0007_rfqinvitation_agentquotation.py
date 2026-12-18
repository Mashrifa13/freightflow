from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [('core', '0006_raterequest_email_content')]

    operations = [
        migrations.CreateModel(
            name='AgentQuotation',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('quotation_date', models.DateField()), ('validity_date', models.DateField()),
                ('currency', models.CharField(default='USD', max_length=10)),
                ('freight_charges', models.JSONField(blank=True, default=list)), ('origin_charges', models.JSONField(blank=True, default=list)),
                ('destination_charges', models.JSONField(blank=True, default=list)), ('other_charges', models.JSONField(blank=True, default=list)),
                ('total_freight', models.DecimalField(decimal_places=2, default=0, max_digits=14)), ('total_origin', models.DecimalField(decimal_places=2, default=0, max_digits=14)),
                ('total_destination', models.DecimalField(decimal_places=2, default=0, max_digits=14)), ('total_other', models.DecimalField(decimal_places=2, default=0, max_digits=14)),
                ('total_buying_rate', models.DecimalField(decimal_places=2, max_digits=14)), ('status', models.CharField(default='Pending Review', max_length=30)),
                ('remarks', models.TextField(blank=True)), ('submitted_at', models.DateTimeField(auto_now_add=True)), ('updated_at', models.DateTimeField(auto_now=True)),
                ('agent', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='quotations', to='core.agent')),
                ('rate_request', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='agent_quotations', to='core.raterequest')),
            ],
        ),
        migrations.CreateModel(
            name='RFQInvitation',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('token_hash', models.CharField(max_length=64, unique=True)), ('status', models.CharField(choices=[('Sent', 'Sent'), ('Submitted', 'Submitted'), ('Expired', 'Expired')], default='Sent', max_length=20)),
                ('sent_at', models.DateTimeField(blank=True, null=True)), ('submitted_at', models.DateTimeField(blank=True, null=True)), ('created_at', models.DateTimeField(auto_now_add=True)), ('updated_at', models.DateTimeField(auto_now=True)),
                ('agent', models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name='rfq_invitations', to='core.agent')),
                ('rate_request', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='invitations', to='core.raterequest')),
            ],
        ),
        migrations.AddConstraint(model_name='agentquotation', constraint=models.UniqueConstraint(fields=('rate_request', 'agent'), name='one_quote_per_rfq_agent')),
        migrations.AddConstraint(model_name='rfqinvitation', constraint=models.UniqueConstraint(fields=('rate_request', 'agent'), name='one_invitation_per_rfq_agent')),
    ]
