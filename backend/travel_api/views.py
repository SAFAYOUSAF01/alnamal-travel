from rest_framework import viewsets
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate
from django.template.loader import get_template
from xhtml2pdf import pisa
import json

from .models import Destination, CustomUser
from .serializers import DestinationSerializer


# API View for Destination model
class DestinationViewSet(viewsets.ModelViewSet):
    queryset = Destination.objects.all()
    serializer_class = DestinationSerializer


# Function to handle JSON response with error messages
def error_response(message, status=400):
    return JsonResponse({'error': message}, status=status)


# User Registration & Login Handler
@csrf_exempt
def user_auth(request, action):
    if request.method != 'POST':
        return error_response('Invalid request method.', status=405)

    try:
        data = json.loads(request.body.decode('utf-8'))
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')

        if action == 'register':
            if not username or not email or not password:
                return error_response('All fields are required.')
            if CustomUser.objects.filter(username=username).exists():
                return error_response('Username already exists.')
            if CustomUser.objects.filter(email=email).exists():
                return error_response('Email already registered.')

            user = CustomUser.objects.create_user(
                username=username,
                email=email,
                password=password,
                role=data.get('role', 'agent')
            )
            return JsonResponse({'message': 'User registered successfully.'}, status=201)

        elif action == 'login':
            user = authenticate(username=username, password=password)
            if user:
                return JsonResponse({'message': 'Login successful', 'username': user.username, 'role': user.role})
            else:
                return error_response('Invalid username or password', status=401)

    except Exception as e:
        return error_response(str(e), status=500)


# Register & Login Views
def register_user(request):
    return user_auth(request, 'register')


def login_user(request):
    return user_auth(request, 'login')

from rest_framework import generics, filters
from django_filters.rest_framework import DjangoFilterBackend
from .models import NewRegistration
from .serializers import AgentListReportSerializer

class AgentListReportView(generics.ListAPIView):
    queryset = NewRegistration.objects.all()
    serializer_class = AgentListReportSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['office_type', 'created_at']
    ordering_fields = ['created_at']
