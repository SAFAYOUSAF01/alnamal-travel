# forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import NewAgencyRegistration

class NewAgencyRegistrationForm(UserCreationForm):
    class Meta:
        model = NewAgencyRegistration
        fields = (
            'agent_group', 'authorized_by', 'office_type', 'key_account_manager', 'payment_type',
            'office_name', 'official_company_name', 'office_id',
            'title', 'first_name', 'last_name', 'email', 'phone',
            'registration_number', 'tax_number', 'country', 'city', 'zip_code', 'address',
            'company_url', 'official_email', 'office_number', 'emergency_phone_number', 'skype_id',
        )