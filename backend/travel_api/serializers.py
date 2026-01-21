from rest_framework import serializers
from .models import Destination

class DestinationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Destination
        fields = '__all__'

from rest_framework import serializers
from .models import NewRegistration

class AgentListReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = NewRegistration
        fields = [
            'office_name', 'office_type', 'registration_type', 'country',
            'city', 'email_login', 'official_email', 'authorized_by',
            'office_id', 'created_at'
        ]
