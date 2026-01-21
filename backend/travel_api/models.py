from django.contrib.auth.models import AbstractUser
from django.db import models
from django.contrib.auth import get_user_model
from django.forms import ValidationError
from django.utils import timezone
# ⬹ Custom User Model
class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('superadmin', 'Super Admin'),('staff', 'Staff'),('agent', 'Agent'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    def __str__(self):
        return self.username

# ⬹ Destination Model
class Destination(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    location = models.CharField(max_length=100)
    image = models.ImageField(upload_to='destinations/', null=True, blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    available = models.BooleanField(default=True)

    def __str__(self):
        return self.name

# ⬹ Travel Package Model
class Package(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    destination = models.ForeignKey(Destination, on_delete=models.CASCADE)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    duration = models.CharField(max_length=50)  # Example: "5 Days, 4 Nights"
    from_date = models.DateField(null=True, blank=True)
    to_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return self.title

# ⬹ Flight Model
class Flight(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),('Confirmed', 'Confirmed'),('Cancelled', 'Cancelled'),
    )

    TRIP_TYPE_CHOICES = (
        ('Round Trip', 'Round Trip'),('One Way', 'One Way'),('Multiple Destination', 'Multiple Destination'),
    )

    CLASS_TYPE_CHOICES = (
        ('Economy', 'Economy'),('Premium Economy', 'Premium Economy'),
        ('Business', 'Business'),('First', 'First'),('Executive Economy', 'Executive Economy'),
    )

    AIRLINE_CHOICES = (
        ('FLYDUBAI', 'FLYDUBAI'),('AIRBLUE', 'AIRBLUE'),('TRAVELPORT', 'TRAVELPORT'),
    )

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    trip_type = models.CharField(max_length=20, choices=TRIP_TYPE_CHOICES, default='Round Trip')
    from_location = models.CharField(max_length=100, default='Unknown')
    to_location = models.CharField(max_length=100, default='Unknown')
    from_date = models.DateField(default=timezone.now)
    to_date = models.DateField(null=True, blank=True)
    travel_class = models.CharField(max_length=20, choices=CLASS_TYPE_CHOICES, default='Economy')
    adults = models.PositiveIntegerField(default=1)
    children = models.PositiveIntegerField(default=0, help_text="Number of children aged 2-12 years")
    infants = models.PositiveIntegerField(default=0, help_text="Number of infants aged under 2 years")
    booking_date = models.DateField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    airlines_selected = models.CharField(max_length=200, choices=AIRLINE_CHOICES, blank=True)

    def clean(self):
        current_date = timezone.now().date()
        if self.from_date < current_date:
            raise ValidationError({'from_date': 'Departure date cannot be in the past.'})
        if self.to_date and self.to_date < self.from_date:
            raise ValidationError({'to_date': 'Return date cannot be earlier than departure date.'})
        if self.from_location == self.to_location:
            raise ValidationError({'to_location': 'Departure and arrival locations must be different.'})

    def __str__(self):
        return f"{self.user.username} - {self.from_location} to {self.to_location}"

class FlightSegment(models.Model):
    flight = models.ForeignKey(Flight, on_delete=models.CASCADE, related_name='segments')
    from_location = models.CharField(max_length=100)
    to_location = models.CharField(max_length=100)
    from_date = models.DateField()
    to_date = models.DateField(null=True, blank=True)
    travel_class = models.CharField(max_length=20, choices=Flight.CLASS_TYPE_CHOICES, default='Economy')

    def clean(self):
        current_date = timezone.now().date()
        if self.from_date < current_date:
            raise ValidationError({'from_date': 'Departure date cannot be in the past.'})
        if self.to_date and self.to_date < self.from_date:
            raise ValidationError({'to_date': 'Arrival date cannot be earlier than departure date.'})
        if self.from_location == self.to_location:
            raise ValidationError({'to_location': 'Departure and arrival locations must be different.'})

    def __str__(self):
        return f"{self.from_location} to {self.to_location} on {self.from_date}"

# ⬹ Review/Feedback Model
class Review(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    destination = models.ForeignKey(Destination, on_delete=models.CASCADE)
    rating = models.PositiveIntegerField()
    comment = models.TextField()
    date_posted = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Review by {self.user.username} on {self.destination.name}"


# ⬹ Inquiry/Contact Model
class Inquiry(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Inquiry from {self.name} - {self.subject}"


# ⬹ Define GDS choices globally
GDS_CHOICES = [
    ("SABRE", "SABRE"),("TRAVELPORT", "TRAVELPORT"),("HITIT", "HITIT"),
]

# ⬹ Booking Type choices
BOOKING_TYPE_CHOICES = [
    ('', 'Select Booking Type -'),('Flight', 'Flight'),('Flight Group', 'Flight Group'),
    ('Insurance', 'Insurance'),('Visa', 'Visa'),('Hotel', 'Hotel'),('Transfer', 'Transfer'),
    ('Umrah Visa', 'Umrah Visa'),('Umrah', 'Umrah'),('Ticket', 'Ticket'),('Invoice', 'Invoice'),
]

# ⬹ Booking Archive Model 
class BookingArchive(models.Model):
    booking_type = models.CharField(max_length=50, choices=BOOKING_TYPE_CHOICES, blank=True)
    passenger_name = models.CharField(max_length=100)
    PNR = models.CharField(max_length=20)
    document_number = models.CharField(max_length=50)
    invoice_number = models.CharField(max_length=50)
    book_id = models.CharField(max_length=50)
    document = models.CharField(max_length=100)
    status = models.CharField(max_length=20)
    hx_buster = models.BooleanField(default=False)
    cancellation_days = models.IntegerField(null=True, blank=True)
    gds = models.CharField(max_length=50, choices=GDS_CHOICES, blank=True, null=True)
    flight_manifest = models.CharField(max_length=100)
    departure_date = models.DateField()
    flight_code = models.CharField(max_length=50)
    flight_number = models.CharField(max_length=50)
    cancel_pending_flight_groups = models.BooleanField(default=False)
    from_date = models.DateField(null=True, blank=True)
    to_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return self.PNR


# ⬹ Collection Model
class Collection(models.Model):
    date_time = models.DateTimeField(auto_now_add=True)
    office = models.CharField(max_length=100)
    view_statement = models.BooleanField(default=False)
    view_deposit_slip = models.BooleanField(default=False)
    status_by_bank = models.CharField(max_length=50)
    bank = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    bank_receipt = models.CharField(max_length=100)

    def __str__(self):
        return f"Collection - {self.office} on {self.date_time}"


# ⬹ Umrah Request Model
class UmrahRequest(models.Model):
    date = models.DateField(null=True, blank=True)
    booking_type = models.CharField(max_length=50)
    booking_id_supplier = models.CharField(max_length=100)
    office_name = models.CharField(max_length=100)
    request_status = models.CharField(max_length=50)
    quotation_id = models.CharField(max_length=100)

    def __str__(self):
        return f"UmrahRequest {self.booking_id_supplier} on {self.date}"


class FlightGroup(models.Model):
    group_code = models.CharField(max_length=50)
    from_date = models.DateField(null=True, blank=True)
    to_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return self.group_code


class DatabaseBackup(models.Model):
    backup_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Backup on {self.backup_date}"


class AdminTask(models.Model):
    task_name = models.CharField(max_length=100)

    def __str__(self):
        return self.task_name


class ChatMessage(models.Model):
    sender = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message from {self.sender.username} at {self.timestamp}"

    # ⬹ Reservation Submenu Models

class HotelBooking(models.Model):
    NATIONALITY_CHOICES = [
    ('Afghanistan', 'Afghanistan'),('Albania', 'Albania'),('Algeria', 'Algeria'),('Andorra', 'Andorra'),('Angola', 'Angola'),
    ('Antigua and Barbuda', 'Antigua and Barbuda'),('Argentina', 'Argentina'),('Armenia', 'Armenia'),
    ('Australia', 'Australia'),('Austria', 'Austria'),('Azerbaijan', 'Azerbaijan'),('Bahamas', 'Bahamas'),
    ('Bahrain', 'Bahrain'),('Bangladesh', 'Bangladesh'),('Barbados', 'Barbados'),('Belarus', 'Belarus'),
    ('Belgium', 'Belgium'),('Belize', 'Belize'),('Benin', 'Benin'),('Bhutan', 'Bhutan'),('Bolivia', 'Bolivia'),
    ('Bosnia and Herzegovina', 'Bosnia and Herzegovina'),('Botswana', 'Botswana'),('Brazil', 'Brazil'),('Brunei', 'Brunei'),('Bulgaria', 'Bulgaria'),
    ('Burkina Faso', 'Burkina Faso'),('Burundi', 'Burundi'),('Cambodia', 'Cambodia'),('Cameroon', 'Cameroon'),
    ('Canada', 'Canada'),('Cape Verde', 'Cape Verde'),('Central African Republic', 'Central African Republic'),
    ('Chad', 'Chad'),('Chile', 'Chile'),('China', 'China'),('Colombia', 'Colombia'),('Comoros', 'Comoros'),
    ('Congo (Brazzaville)', 'Congo (Brazzaville)'),('Congo (Kinshasa)', 'Congo (Kinshasa)'),
    ('Costa Rica', 'Costa Rica'),('Croatia', 'Croatia'),('Cuba', 'Cuba'),('Cyprus', 'Cyprus'),
    ('Czech Republic', 'Czech Republic'),('Denmark', 'Denmark'),('Djibouti', 'Djibouti'),('Dominica', 'Dominica'),
    ('Dominican Republic', 'Dominican Republic'),('Ecuador', 'Ecuador'),('Egypt', 'Egypt'),('El Salvador', 'El Salvador'),
    ('Equatorial Guinea', 'Equatorial Guinea'),('Eritrea', 'Eritrea'),('Estonia', 'Estonia'),('Eswatini', 'Eswatini'),
    ('Ethiopia', 'Ethiopia'),('Fiji', 'Fiji'),('Finland', 'Finland'),('France', 'France'),('Gabon', 'Gabon'),
    ('Gambia', 'Gambia'),('Georgia', 'Georgia'),('Germany', 'Germany'),('Ghana', 'Ghana'),('Greece', 'Greece'),
    ('Grenada', 'Grenada'),('Guatemala', 'Guatemala'),('Guinea', 'Guinea'),('Guinea-Bissau', 'Guinea-Bissau'),
    ('Guyana', 'Guyana'),('Haiti', 'Haiti'),('Honduras', 'Honduras'),('Hungary', 'Hungary'),('Iceland', 'Iceland'),
    ('India', 'India'),('Indonesia', 'Indonesia'),('Iran', 'Iran'),('Iraq', 'Iraq'),('Ireland', 'Ireland'),
    ('Israel', 'Israel'),('Italy', 'Italy'),('Jamaica', 'Jamaica'),('Japan', 'Japan'),('Jordan', 'Jordan'),
    ('Kazakhstan', 'Kazakhstan'),('Kenya', 'Kenya'),('Kiribati', 'Kiribati'),('Korea (North)', 'Korea (North)'),
    ('Korea (South)', 'Korea (South)'),('Kuwait', 'Kuwait'),('Kyrgyzstan', 'Kyrgyzstan'),('Laos', 'Laos'),
    ('Latvia', 'Latvia'),('Lebanon', 'Lebanon'),('Lesotho', 'Lesotho'),('Liberia', 'Liberia'),('Libya', 'Libya'),
    ('Liechtenstein', 'Liechtenstein'),('Lithuania', 'Lithuania'),('Luxembourg', 'Luxembourg'),('Madagascar', 'Madagascar'),
    ('Malawi', 'Malawi'),('Malaysia', 'Malaysia'),('Maldives', 'Maldives'),('Mali', 'Mali'),('Malta', 'Malta'),
    ('Marshall Islands', 'Marshall Islands'),('Mauritania', 'Mauritania'),('Mauritius', 'Mauritius'),('Mexico', 'Mexico'),
    ('Micronesia', 'Micronesia'),('Moldova', 'Moldova'),('Monaco', 'Monaco'),('Mongolia', 'Mongolia'),
    ('Montenegro', 'Montenegro'),('Morocco', 'Morocco'),('Mozambique', 'Mozambique'),('Myanmar', 'Myanmar'),
    ('Namibia', 'Namibia'),('Nauru', 'Nauru'),('Nepal', 'Nepal'),('Netherlands', 'Netherlands'),
    ('New Zealand', 'New Zealand'),('Nicaragua', 'Nicaragua'),('Niger', 'Niger'),('Nigeria', 'Nigeria'),
    ('Norway', 'Norway'),('Oman', 'Oman'),('Pakistan', 'Pakistan'),('Palau', 'Palau'),('Panama', 'Panama'),
    ('Papua New Guinea', 'Papua New Guinea'),('Paraguay', 'Paraguay'),('Peru', 'Peru'),('Philippines', 'Philippines'),
    ('Poland', 'Poland'),('Portugal', 'Portugal'),('Qatar', 'Qatar'),('Romania', 'Romania'),('Russia', 'Russia'),
    ('Rwanda', 'Rwanda'),('Saint Kitts and Nevis', 'Saint Kitts and Nevis'),('Saint Lucia', 'Saint Lucia'),
    ('Saint Vincent and the Grenadines', 'Saint Vincent and the Grenadines'),('Samoa', 'Samoa'),('San Marino', 'San Marino'),
    ('Sao Tome and Principe', 'Sao Tome and Principe'),('Saudi Arabia', 'Saudi Arabia'),('Senegal', 'Senegal'),('Serbia', 'Serbia'),
    ('Seychelles', 'Seychelles'),('Sierra Leone', 'Sierra Leone'),('Singapore', 'Singapore'),
    ('Slovakia', 'Slovakia'),('Slovenia', 'Slovenia'),('Solomon Islands', 'Solomon Islands'),('Somalia', 'Somalia'),
    ('South Africa', 'South Africa'),('South Sudan', 'South Sudan'),('Spain', 'Spain'),('Sri Lanka', 'Sri Lanka'),
    ('Sudan', 'Sudan'),('Suriname', 'Suriname'),('Sweden', 'Sweden'),('Switzerland', 'Switzerland'),
    ('Syria', 'Syria'),('Taiwan', 'Taiwan'),('Tajikistan', 'Tajikistan'),('Tanzania', 'Tanzania'),
    ('Thailand', 'Thailand'),('Timor-Leste', 'Timor-Leste'),('Togo', 'Togo'),('Tonga', 'Tonga'),
    ('Trinidad and Tobago', 'Trinidad and Tobago'),('Tunisia', 'Tunisia'),('Turkey', 'Turkey'),
    ('Turkmenistan', 'Turkmenistan'),('Tuvalu', 'Tuvalu'),('Uganda', 'Uganda'),('Ukraine', 'Ukraine'),
    ('United Arab Emirates', 'United Arab Emirates'),('United Kingdom', 'United Kingdom'),
    ('United States', 'United States'),('Uruguay', 'Uruguay'),('Uzbekistan', 'Uzbekistan'),
    ('Vanuatu', 'Vanuatu'),('Vatican City', 'Vatican City'),('Venezuela', 'Venezuela'),
    ('Vietnam', 'Vietnam'),('Yemen', 'Yemen'),('Zambia', 'Zambia'),('Zimbabwe', 'Zimbabwe'),
    ]

    ROOM_CHOICES = [
    ('Single', 'Single'),('Double', 'Double'),('Suite', 'Suite'),('Deluxe', 'Deluxe'),
    ]

    ADULTS_CHOICES = [(i, str(i)) for i in range(1, 11)]  # Dropdown for 1 to 10 adults
    CHILDREN_CHOICES = [(i, str(i)) for i in range(0, 6)]  # Dropdown for 0 to 5 children
    nationality = models.CharField(max_length=100, choices=NATIONALITY_CHOICES, default='Pakistan')  # Dropdown for nationality
    check_in = models.DateField()
    check_out = models.DateField()
    hotel_location = models.CharField(max_length=100)  # Hotel location
    room = models.CharField(max_length=50, choices=ROOM_CHOICES, default='Single')  # Dropdown for room type
    adults = models.PositiveIntegerField(choices=ADULTS_CHOICES, default=1)  # Dropdown for adults
    children = models.PositiveIntegerField(choices=CHILDREN_CHOICES, default=0)  # Dropdown for children

def __str__(self):
    return f"Booking {self.reference_number} - {self.guest_name}"


class Company(models.Model):
    name = models.CharField(max_length=100)

def __str__(self):
    return self.name


class UmrahBooking(models.Model):
    # General Information
    customer = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='umrah_bookings_customer')
    passenger_type = models.CharField(max_length=20, choices=[('ADULT', 'Adult'), ('CHILD', 'Child')])
    title = models.CharField(max_length=10, choices=[('MR', 'Mr'), ('MRS', 'Mrs'), ('MS', 'Ms')])
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    passport_no = models.CharField(max_length=50)
    visa_no = models.CharField(max_length=50)
    # Flight Information
    arrival_flight = models.CharField(max_length=50)
    arrival_flight_date = models.DateField()
    arrival_origin = models.CharField(max_length=100)
    arrival_destination = models.CharField(max_length=100)
    arrival_departure_time = models.TimeField()
    arrival_arrival_time = models.TimeField()
    departure_flight = models.CharField(max_length=50)
    departure_flight_date = models.DateField()
    departure_origin = models.CharField(max_length=100)
    departure_destination = models.CharField(max_length=100)
    departure_departure_time = models.TimeField()
    departure_arrival_time = models.TimeField()
    # Reverse accessors for both 'company' and 'customer' are now distinct:
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='umrah_bookings_company')
    # PNR 
    pnr = models.CharField(max_length=50) 
    # Remarks
    remarks = models.TextField(blank=True, null=True)
    # Dates
    date_of_travel = models.DateField()
    from_date = models.DateField(null=True, blank=True)
    to_date = models.DateField(null=True, blank=True)

def __str__(self):
    return f"{self.first_name} {self.last_name} ({self.passport_no})"



class PNRImport(models.Model):
    pnr = models.CharField(max_length=50, blank=True, null=True)  
    last_name = models.CharField(max_length=100)
    gds = models.CharField(
    max_length=50,
    choices=[
    ('AIRBLUE', 'AIRBLUE'),('AIRSIAL', 'AIRSIAL'),('SERENE', 'SERENE'),('HITIT', 'HITIT'),
    ('SABRE', 'SABRE'),('TRAVELPORT', 'TRAVELPORT'),('FLYDUBAI', 'FLYDUBAI'),
    ('AIR ARABIA', 'AIR ARABIA'),('SALAM AIR', 'SALAM AIR'),('OMAN AIR', 'OMAN AIR'),
    ('JAZEERA AIR', 'JAZEERA AIR'),('FLYNAS WEB ID', 'FLYNAS WEB ID'),('FLY JINNAH', 'FLY JINNAH'),
    ],
    verbose_name='Select GDS'
    )
    company = models.ForeignKey('Company', on_delete=models.CASCADE)

def __str__(self):
    return f"{self.pnr} - {self.last_name}"


class VisaRequest(models.Model):
    applicant_name = models.CharField(max_length=100)
    nationality = models.CharField(max_length=50)
    visa_type = models.CharField(max_length=50)
    from_date = models.DateField(null=True, blank=True)
    to_date = models.DateField(null=True, blank=True)

def __str__(self):
    return self.applicant_name


class TravelInsurance(models.Model):
    INSURANCE_FOR_CHOICES = [
        ('SELF', 'Self'),('FAMILY', 'Family'),
    ]

    INSURANCE_COMPANY_CHOICES = [
        ('Al Namal Travel Aviations', 'Al Namal Travel Aviations'),
        # Add more if needed
    ]

    TRAVEL_GUARD_PACKAGE_CHOICES = [
        ('SCHENGEN_COUNTRIES', 'Schengen Countries'),('REST_OF_WORLD', 'Rest of World'),
        ('WORLDWIDE', 'Worldwide'),('STUDENT_PLAN', 'Student Plan'),
    ]

    COVERAGE_PLAN_CHOICES = [
        ('HAJJ_UMRAH', 'Hajj & Umrah'),('OTHER', 'Other'),  # If there are more, add here
    ]

    UNDERWRITING_CHOICES = [
        ('TRAVEL_HEALTH_GUARD', 'Travel & Health Guard Insurance Policy'),
    ]

    COVID_CHOICES = [
        ('COVERED', 'Covered'),('NOT_COVERED', 'Not Covered'),
    ]

    PACKAGE_CHOICES = [
        ('WORLDWIDE', 'Worldwide'),('REST_OF_WORLD', 'Rest of World'),
        ('SCHENGEN_COUNTRIES', 'Schengen Countries'),('STUDENT_PLAN', 'Student Plan'),
    ]

    COUNTRY_CHOICES = TRAVEL_GUARD_PACKAGE_CHOICES  # Same choices reused

    PLAN_CHOICES = [
        ('PLATINUM', 'PLATINUM'),# Add more plans if needed
    ]

    # New Top Section
    travel_guard_package = models.CharField(max_length=30, choices=TRAVEL_GUARD_PACKAGE_CHOICES)
    coverage_plan = models.CharField(max_length=30, choices=COVERAGE_PLAN_CHOICES)
    underwriting = models.CharField(max_length=50, choices=UNDERWRITING_CHOICES)
    covid = models.CharField(max_length=20, choices=COVID_CHOICES)
    package = models.CharField(max_length=30, choices=PACKAGE_CHOICES)

    # Existing Section
    insurance_for = models.CharField(max_length=10, choices=INSURANCE_FOR_CHOICES)
    insurance_company = models.CharField(max_length=100, choices=INSURANCE_COMPANY_CHOICES)
    traveler_email = models.EmailField()
    full_name = models.CharField(max_length=100)
    nic = models.CharField(max_length=20)  # CNIC / NICOP
    passport_no = models.CharField(max_length=50)
    dob = models.DateField()
    contact_no = models.CharField(max_length=15)
    address = models.CharField(max_length=255)
    beneficiary = models.CharField(max_length=100)
    relationship = models.CharField(max_length=50)
    # Travel Plan Section
    country_to_travel = models.CharField(max_length=100, choices=COUNTRY_CHOICES)
    plan_required = models.CharField(max_length=50, choices=PLAN_CHOICES)
    active_tax_payer = models.BooleanField(default=False)
    ntn_no = models.CharField(max_length=20, null=True, blank=True)
    coverage_start = models.DateField()
    coverage_end = models.DateField()
    from_date = models.DateField(null=True, blank=True)
    to_date = models.DateField(null=True, blank=True)
    remarks = models.TextField(null=True, blank=True)

    # Family Section
    single_or_family = models.BooleanField(default=False)  # False = Single, True = Family
    spouse_name = models.CharField(max_length=100, null=True, blank=True)
    child_name_1 = models.CharField(max_length=100, null=True, blank=True)
    child_name_2 = models.CharField(max_length=100, null=True, blank=True)
    child_name_3 = models.CharField(max_length=100, null=True, blank=True)
    age_spouse = models.IntegerField(null=True, blank=True)
    age_child_1 = models.IntegerField(null=True, blank=True)
    age_child_2 = models.IntegerField(null=True, blank=True)
    age_child_3 = models.IntegerField(null=True, blank=True)
    passport_no_spouse = models.CharField(max_length=50, null=True, blank=True)
    passport_no_child_1 = models.CharField(max_length=50, null=True, blank=True)
    passport_no_child_2 = models.CharField(max_length=50, null=True, blank=True)
    passport_no_child_3 = models.CharField(max_length=50, null=True, blank=True)

    def __str__(self):
        return f"{self.full_name} - {self.insurance_company}"

    def save(self, *args, **kwargs):
        # Validation: Age restrictions
        if self.age_spouse and self.age_spouse > 86:
            raise ValueError("Spouse age should be less than or equal to 86 years.")
        if self.age_child_1 and self.age_child_1 > 18:
            raise ValueError("Child age should be less than or equal to 18 years.")
        if self.age_child_2 and self.age_child_2 > 18:
            raise ValueError("Child age should be less than or equal to 18 years.")
        if self.age_child_3 and self.age_child_3 > 18:
            raise ValueError("Child age should be less than or equal to 18 years.")
        super().save(*args, **kwargs)


class CallCenterRequest(models.Model):
    STATUS_CHOICES = (
    ("new", "New"),("pending", "Pending"),
    ("refund_process", "Refund Process"),("completed", "Completed"),
    )
    REQUEST_TYPE_CHOICES = (
    ("query", "Query"),("complaint", "Complaint"),("refund", "Refund"),("other", "Other"),
    )

    agent = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, related_name="callcenter_requests")
    name = models.CharField(max_length=100)
    username = models.CharField(max_length=100)
    booking_id = models.CharField(max_length=50)
    call_center_staff = models.CharField(max_length=100)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default="new")
    request_type = models.CharField(max_length=50, choices=REQUEST_TYPE_CHOICES, default="query")
    description = models.TextField()
    date_time = models.DateTimeField(auto_now_add=True)

def __str__(self):
    return f"{self.name} ({self.status})"


class Promotions(models.Model):
    PROMOTION_TYPE_CHOICES = [
        ('FLASH_NEWS', 'Flash News'),('FLIGHT_GROUPS', 'Flight Groups'),('CIRCULAR', 'Circular'),
        ('GENERAL_PROMOTION', 'Promotions'),('FLYDUBAI_PROMOTION', 'FlyDubai Promotions'),
    ]

    PASSENGER_TYPE_CHOICES = [
        ('Adult', 'Adult'),('Child', 'Child'),('Infant', 'Infant'),
    ]

    GROUP_TYPE_CHOICES = [
        ('Umrah', 'Umrah'),('Hajj', 'Hajj'),('Tourism', 'Tourism'),
    ]

    # General Promotion Fields
    title = models.CharField(max_length=100)
    promotion_type = models.CharField(max_length=50, choices=PROMOTION_TYPE_CHOICES)
    content = models.TextField(null=True, blank=True)
    image = models.ImageField(upload_to='promotion_images/', null=True, blank=True)
    date_created = models.DateTimeField(auto_now_add=True)

    # Flight Group Specific Fields (optional)
    default_selection_option = models.CharField(max_length=50, choices=GROUP_TYPE_CHOICES, null=True, blank=True)
    total_seats = models.PositiveIntegerField(null=True, blank=True)
    supplier_name = models.CharField(max_length=100, null=True, blank=True)
    group_type = models.CharField(max_length=50, choices=GROUP_TYPE_CHOICES, null=True, blank=True)
    pnr = models.CharField(max_length=100, null=True, blank=True)
    passenger_type = models.CharField(max_length=50, choices=PASSENGER_TYPE_CHOICES, null=True, blank=True)
    price_per_passenger = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    supplier_pay_bill = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    flight = models.CharField(max_length=10, null=True, blank=True, help_text="e.g. PK")
    flight_number = models.CharField(max_length=10, null=True, blank=True, help_text="e.g. 301")
    origin = models.CharField(max_length=100, null=True, blank=True)
    destination = models.CharField(max_length=100, null=True, blank=True)
    departure_date = models.DateField(null=True, blank=True)
    departure_time = models.TimeField(null=True, blank=True)
    arrival_date = models.DateField(null=True, blank=True)
    arrival_time = models.TimeField(null=True, blank=True)
    baggage_info = models.CharField(max_length=255, null=True, blank=True)

    def __str__(self):
        return f"{self.get_promotion_type_display()} - {self.title}"

    class Meta:
        ordering = ['-date_created']

    @staticmethod
    def get_flash_news():
        return Promotions.objects.filter(promotion_type='FLASH_NEWS')

    @staticmethod
    def add_flash_news(title, content=None, image=None):
        return Promotions.objects.create(title=title,promotion_type='FLASH_NEWS',content=content,image=image)
class Visa(models.Model):
    VISA_TYPE_CHOICES = [
        ('T', 'Tourist Visa'),('B', 'Business Visa'),('S', 'Student Visa'),('TR', 'Transit Visa'),
    ]

    PASSENGER_TYPE_CHOICES = [
        ('adult', 'Adult'),('child', 'Child'),('infant', 'Infant'),
    ]

    CURRENCY_CHOICES = [
        ('PKR', 'Pak Rupee'),('SAR', 'Saudi Riyal'),
        ('GBP', 'British Pound'),('AED', 'UAE Dirham'),('USD', 'US Dollar'),
    ]

    country_code = models.CharField(max_length=2, blank=True)
    country_name = models.CharField(max_length=100, blank=True)
    supplier = models.CharField(max_length=100, blank=True, help_text="Enter supplier name manually")
    visa_type = models.CharField(max_length=2, choices=VISA_TYPE_CHOICES, default='T')
    passenger_type = models.CharField(max_length=10, choices=PASSENGER_TYPE_CHOICES, default='adult')
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, default='PKR')
    payable_value = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    payable_value_currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, blank=True, null=True)
    payable_price_pkr = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    receivable_value = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    receivable_value_currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES, blank=True, null=True)
    receivable_price_pkr = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    terms_conditions = models.CharField(max_length=255,blank=True,null=True,help_text="Optional: Add any terms and conditions related to this visa.")

    visa_requirements = models.TextField(blank=True, help_text="Enter the visa requirements for this visa type and country.")

    def __str__(self):
        return f"Visa for {self.country_code or 'Unknown'} ({self.get_visa_type_display()})"

    def save(self, *args, **kwargs):
        if not self.country_name and self.country_code:
            self.country_name = self.country_code
        super().save(*args, **kwargs)

class Umrah(models.Model):
    AGENCY_CHOICES = [
        ('Transfer', 'Transfer'),('Visa Supplier', 'Visa Supplier'),('Transfer Supplier', 'Transfer Supplier'),
        ('Hotel Room Type', 'Hotel Room Type'),('Umrah Hotel Rates', 'Umrah Hotel Rates'),
    ]
    
    CITY_CHOICES = [
        ('Makkah', 'Makkah'),('Maddianah', 'Maddianah'),
    ]

    CATEGORY_CHOICES = [
        ('Building star', 'Building star'),('2 star', '2 star'),
        ('3 star', '3 star'),('4 star', '4 star'),('5 star', '5 star'),
    ]
    
    ROUTE_CHOICES = [
        ('Makkah to Madinah', 'Makkah to Madinah'),('Madinah to Makkah', 'Madinah to Makkah'),
    ]
    
    VEHICLE_TYPE_CHOICES = [
        ('Bus', 'Bus'),('Car', 'Car'),('Van', 'Van'),('Luxury Coach', 'Luxury Coach'),
    ]
    
    MAKKAH_HOTEL_CHOICES = [
        ('Qasr E Saad', 'Qasr E Saad'),('Land Premium', 'Land Premium'),
        ('Hadaya Towers', 'Hadaya Towers'),('Johra / Dairy Al Majad', 'Johra / Dairy Al Majad'),
        ('Rushad Al Majad', 'Rushad Al Majad'),('Kiswah Towers', 'Kiswah Towers'),('Voco******', 'Voco******'),
        ('Self Accomodation-Makkah', 'Self Accomodation-Makkah'),('Yasmin Al Majad', 'Yasmin Al Majad'),
        ('Saif Al Majd', 'Saif Al Majd'),('Emaar Al Zehbi', 'Emaar Al Zehbi'),
        ('Hibra Hijra 4', 'Hibra Hijra 4'),('Asala Makkah', 'Asala Makkah'),
        ('Emaar Sultan', 'Emaar Sultan'),('Grand Hedaya Hotel', 'Grand Hedaya Hotel'),
        ('Hadaya Tul Kubra', 'Hadaya Tul Kubra'),('Tara Al Khalil', 'Tara Al Khalil'),
    ]
    
    MADINAH_HOTEL_CHOICES = [
        ('Jood Ul Marjan 2', 'Jood Ul Marjan 2'),
        ('Minar Al Madina/Rose Daimond', 'Minar Al Madina/Rose Daimond'),
        ('Wadiyar Madina', 'Wadiyar Madina'),('Rua Al Khair', 'Rua Al Khair'),
        ('Bir Ul Iman', 'Bir Ul Iman'),('Rua Taiba', 'Rua Taiba'),
        ('Ansar Plus/ Anwar Taqwa', 'Ansar Plus/ Anwar Taqwa'),('Lolo Barka', 'Lolo Barka'),
        ('Self Accomodation-Madinah', 'Self Accomodation-Madinah'),('Karanna Taiba Al Massi', 'Karanna Taiba Al Massi'),
    ]

    ROOM_NATURE_CHOICES = [
        ('Room', 'Room'),('Sharing', 'Sharing'),
    ]
    
    ROOM_NAME_CHOICES = [
        ('Single', 'Single'),('Double', 'Double'),('Triple', 'Triple'),('Quad', 'Quad'),
    ]

    agency = models.CharField(max_length=100, choices=AGENCY_CHOICES)
    city = models.CharField(max_length=100, choices=CITY_CHOICES)
    name = models.CharField(max_length=255)
    hotel_name = models.CharField(max_length=255)
    category = models.CharField(max_length=100, choices=CATEGORY_CHOICES)
    phone = models.CharField(max_length=20)
    email = models.EmailField(max_length=255)
    distance = models.DecimalField(max_digits=5, decimal_places=2)  # e.g., in km
    address = models.TextField()

    route = models.CharField(max_length=100, choices=ROUTE_CHOICES)
    vehicle_type = models.CharField(max_length=100, choices=VEHICLE_TYPE_CHOICES)
    visa_supplier = models.CharField(max_length=255)
    contact = models.CharField(max_length=255)
    logo = models.ImageField(upload_to='logos/', null=True, blank=True)  # Size to be handled in admin/form
    transfer_supplier = models.CharField(max_length=255)

    hotel_in_makkah = models.CharField(max_length=255, choices=MAKKAH_HOTEL_CHOICES, null=True, blank=True)
    hotel_in_madinah = models.CharField(max_length=255, choices=MADINAH_HOTEL_CHOICES, null=True, blank=True)

    room_nature = models.CharField(max_length=100, choices=ROOM_NATURE_CHOICES, null=True, blank=True)
    room_name = models.CharField(max_length=255, choices=ROOM_NAME_CHOICES, null=True, blank=True)
    supplier = models.CharField(max_length=255, null=True, blank=True)
    from_date = models.DateField(null=True, blank=True)
    to_date = models.DateField(null=True, blank=True)
    ROE = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    room_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    pay_sar = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    rec_sar = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    def __str__(self):
        return self.hotel_name

class NewRegistration(models.Model):
    REGISTRATION_TYPE_CHOICES = [
        ('New Agency Registration', 'New Agency Registration'),
        ('New Corporate Registration', 'New Corporate Registration'),
    ]

    AGENT_GROUP_CHOICES = [
        ('Main Office', 'Main Office'),('Category (A+)', 'Category (A+)'),('Category (A)', 'Category (A)'),
        ('Category (B)', 'Category (B)'),('Category (C)', 'Category (C)'),('Test', 'Test'),
    ]

    OFFICE_TYPE_CHOICES = [
        ('Travel Agent', 'Travel Agent'),('Corporate', 'Corporate'),('Travel Consultant', 'Travel Consultant'),
    ]

    KEY_ACCOUNT_MANAGER_CHOICES = [
        ('Hafiz Rahan', 'Hafiz Rahan'),('USAMA SHAUKAT', 'USAMA SHAUKAT'),
        ('Arshad Ali', 'Arshad Ali'),('Abrar Ilahi', 'Abrar Ilahi'),('Ali Raza', 'Ali Raza'),
        ('ALI Hussain', 'ALI Hussain'),('Kanwal Azam', 'Kanwal Azam'),('Arooj Tariq', 'Arooj Tariq'),
        ('Tooba Arif', 'Tooba Arif'),('Aiman Afzal', 'Aiman Afzal'),('Saima Saman', 'Saima Saman'),
        ('Umer Ashraf', 'Umer Ashraf'),('Muhammad Fiaz', 'Muhammad Fiaz'),('FAIQA KOMAL', 'FAIQA KOMAL'),
    ]

    TITLE_CHOICES = [
        ('MR', 'MR'),('MRS', 'MRS'),('MS', 'MS'),
    ]

    registration_type = models.CharField(max_length=50, choices=REGISTRATION_TYPE_CHOICES)
    # Shared for both Agency & Corporate
    agent_group = models.CharField(max_length=100, choices=AGENT_GROUP_CHOICES, blank=True, null=True)
    buyer_group = models.CharField(max_length=100, blank=True, null=True)  # Only for Corporate
    authorized_by = models.CharField(max_length=100, default='Hafiz Rahan')
    office_type = models.CharField(max_length=100, choices=OFFICE_TYPE_CHOICES)
    key_account_manager = models.CharField(max_length=100, choices=KEY_ACCOUNT_MANAGER_CHOICES, default='Ali Raza')
    payment_type = models.CharField(max_length=50, choices=[('Credit', 'Credit')])
    office_name = models.CharField(max_length=25)
    official_company_name = models.CharField(max_length=25)
    office_id = models.CharField(max_length=50, default='TA-321')
    contact_title = models.CharField(max_length=10, choices=TITLE_CHOICES)
    contact_first_name = models.CharField(max_length=50)
    contact_last_name = models.CharField(max_length=50)
    email_login = models.EmailField(max_length=255)
    phone = models.CharField(max_length=20, blank=True, null=True)
    registration_number = models.CharField(max_length=100, blank=True, null=True)
    tax_number = models.CharField(max_length=100, blank=True, null=True)
    country = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    zip_code = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField()
    company_url = models.URLField(max_length=255, blank=True, null=True)
    official_email = models.EmailField(max_length=255)
    office_number = models.CharField(max_length=10)
    emergency_phone_number = models.CharField(max_length=10)
    skype_id = models.CharField(max_length=100, blank=True, null=True)
    password = models.CharField(max_length=128)
    repeat_password = models.CharField(max_length=128)
    created_at = models.DateField(default=timezone.now) 

    def __str__(self):
        return f"{self.office_name} - {self.registration_type}"

class AddNewSupplier(models.Model):
    SUPPLIER_CATEGORY_CHOICES = [
        ('Visa', 'Visa'),('Flights', 'Flights'),('Insurance', 'Insurance'),('Hotels', 'Hotels'),
        ('Umrah', 'Umrah'),('Transfers', 'Transfers'),('Car', 'Car'),('Activity', 'Activity'),
    ]

    BILLING_CYCLE_CHOICES = [
        ('Weekly', 'Weekly'),('Fornight', 'Fornight'),('Monthly', 'Monthly'),('Credit Term', 'Credit Term'),
    ]

    CURRENCY_CHOICES = [
        ('Pak Rupee', 'Pak Rupee'),('Saudi Riyal', 'Saudi Riyal'),
        ('British Pond', 'British Pond'),('UAE Dihram', 'UAE Dihram'),('US Dollar', 'US Dollar'),
    ]

    STATUS_CHOICES = [
        ('Active', 'Active'),('Inactive', 'Inactive'),
    ]

    supplier_category = models.CharField(max_length=50, choices=SUPPLIER_CATEGORY_CHOICES)
    supplier_name = models.CharField(max_length=100)
    contact_number = models.CharField(max_length=20)
    billing_cycle = models.CharField(max_length=50, choices=BILLING_CYCLE_CHOICES)
    currency = models.CharField(max_length=50, choices=CURRENCY_CHOICES)
    contract = models.FileField(upload_to='contracts/', blank=True, null=True)
    email = models.EmailField()
    address = models.TextField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Active')  

    def __str__(self):
        return self.supplier_name

class AgentCategories(models.Model):
    category_name = models.CharField(max_length=100)

class AgentGroup(models.Model):
    CURRENCY_CHOICES = [
        ('Pak Rupee', 'Pak Rupee'),('Saudi Riyal', 'Saudi Riyal'),
        ('British Pond', 'British Pond'),('UAE Dihram', 'UAE Dihram'),('US Dollar', 'US Dollar'),
    ]
    
    PAYMODE_CHOICES = [
        ('Book And Pay Now', 'Book And Pay Now'),('Book And Pay Later', 'Book And Pay Later'),
    ]
    
    BANK_ACCOUNT_CHOICES = [
        ('Bank Alfalah - 1007279734', 'Bank Alfalah - 1007279734'),
        ('Meezan Bank - 0105483968', 'Meezan Bank - 0105483968'),('Habib Bank - 7903799903', 'Habib Bank - 7903799903'),
        ('United Bank - 276741771', 'United Bank - 276741771'),('United Bank - 306251551', 'United Bank - 306251551'),
    ]
    
    TYPE_CHOICES = [
        ('Admin ID', 'Admin ID'),
    ]

    # Agent Group Information
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=100, choices=TYPE_CHOICES)  # Admin ID as the only choice
    # Currency Selection
    currency = models.CharField(max_length=50, choices=CURRENCY_CHOICES)
    # Paymode Choices
    paymode = models.CharField(max_length=50, choices=PAYMODE_CHOICES)
    # Payment Cost
    payment_cost_amount = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    payment_cost_percentage = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    # Bank Account for Agent Group
    bank_account = models.CharField(max_length=100, choices=BANK_ACCOUNT_CHOICES)

    def __str__(self):
        return self.name

class Agents(models.Model):
    ACTIVE = 'Active'
    INACTIVE = 'Inactive'
    PENDING = 'Pending'
    STATUS_CHOICES = [
        (ACTIVE, 'Active'),(INACTIVE, 'Inactive'),(PENDING, 'Pending'),
    ]

    agent_name = models.CharField(max_length=100)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=PENDING)
    registered_date = models.DateField(auto_now_add=True)
    agent_group = models.CharField(max_length=100)
    office_id = models.CharField(max_length=50)
    office_type = models.CharField(max_length=50)
    office_name = models.CharField(max_length=100)
    manager = models.CharField(max_length=100)
    location = models.CharField(max_length=100)
    email = models.EmailField(max_length=100)
    office_phone = models.CharField(max_length=20)
    emergency_phone = models.CharField(max_length=20)
    credit_type = models.CharField(max_length=50)
    credit_limit = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.agent_name


class BankDetails(models.Model):
    bank_name = models.CharField(max_length=100)
    branch = models.CharField(max_length=100)
    swift = models.CharField(max_length=50)
    bank_account_number = models.CharField(max_length=50)
    IBAN = models.CharField(max_length=50)
    beneficiary_name = models.CharField(max_length=100)
    address = models.TextField()    
    # Checkboxes for options like Collection and PIA
    collection = models.BooleanField(default=False)
    PIA = models.BooleanField(default=False)

    def __str__(self):
        return self.bank_name

class Currency(models.Model):
    currency_name = models.CharField(max_length=50)  # Currency Name
    currency_code = models.CharField(max_length=10)  # Currency Code
    rate_of_exchange = models.DecimalField(max_digits=10, decimal_places=2)  # Only 2 digits after decimal

    def __str__(self):
        return f"{self.currency_name} ({self.currency_code})"

class AddRole(models.Model):
    role_name = models.CharField(max_length=100)

class AddPages(models.Model):
    page_name = models.CharField(max_length=100)  # Required by default
    page_url = models.URLField(max_length=200, blank=True, null=True)  # Optional Page URL

    def __str__(self):
        return self.page_name


# Choice definitions
CATEGORY_CHOICES = [
    ('Main Office', 'Main Office'),('Category (A+)', 'Category (A+)'),('Category (A)', 'Category (A)'),
    ('Category (B)', 'Category (B)'),('Category (C)', 'Category (C)'),('Test', 'Test'),
]

OPTION_CHOICES = [
    ('Net Net', 'Net Net'),('PSF', 'PSF'),('Discount', 'Discount'),
]

TYPE_CHOICES = [
    ('Passenger', 'Passenger'),('Airline', 'Airline'),
]

class Pricing(models.Model):
    pricing_type = models.CharField(max_length=100)  # Existing field
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    update_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    international_psf_disc = models.DecimalField("International PSF/Disc %", max_digits=5, decimal_places=2, blank=True, null=True)
    international_psf_option = models.CharField(max_length=10, choices=OPTION_CHOICES, blank=True, null=True)
    without_promo_psf_disc = models.DecimalField("Without Promo PSF/Disc %", max_digits=5, decimal_places=2, blank=True, null=True)
    without_promo_option = models.CharField(max_length=10, choices=OPTION_CHOICES, blank=True, null=True)
    domestic_psf_disc = models.DecimalField("Domestic PSF/Disc %", max_digits=5, decimal_places=2, blank=True, null=True)
    domestic_option = models.CharField(max_length=10, choices=OPTION_CHOICES, blank=True, null=True)
    soto_psf_disc = models.DecimalField("SOTO PSF %", max_digits=5, decimal_places=2, blank=True, null=True)
    soto_option = models.CharField("Discount or PSF", max_length=10, choices=OPTION_CHOICES, blank=True, null=True)
    customer_wht = models.DecimalField("Customer WHT %", max_digits=5, decimal_places=2, blank=True, null=True)
    customer_gst = models.DecimalField("Customer GST %", max_digits=5, decimal_places=2, blank=True, null=True)
    type = models.CharField(max_length=20, choices=TYPE_CHOICES, blank=True, null=True)
    void_charges = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    refund_charges = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

    def __str__(self):
        return self.pricing_type


class AddAirlines(models.Model):
    airline_name = models.CharField(max_length=100)  # Required Airline Name
    commission_code_domestic = models.CharField(max_length=50, blank=True, null=True)
    commission_code_international = models.CharField(max_length=50, blank=True, null=True)
    soto = models.DecimalField("SOTO", max_digits=5, decimal_places=2, blank=True, null=True)
    supplier_wht = models.DecimalField("Supplier WHT", max_digits=5, decimal_places=2, blank=True, null=True)
    code = models.CharField("Airline Code", max_length=10)  # Required
    ticketing_code = models.CharField(max_length=50, blank=True, null=True)
    tour_code = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return f"{self.airline_name} ({self.code})"
class PasswordAPI(models.Model):
    # Common field
    service_name = models.CharField(max_length=100, choices=[
        ("AIRBLUE", "AIRBLUE"),("FLYDUBAI", "FLYDUBAI"),("TRAVELPORT", "TRAVELPORT"),
    ])
    # --- AIRBLUE ---
    airblue_application_id = models.CharField(max_length=100, blank=True, null=True)
    airblue_application_key = models.CharField(max_length=100, blank=True, null=True)
    airblue_agent_id = models.CharField(max_length=100, blank=True, null=True)
    airblue_agent_password = models.CharField(max_length=100, blank=True, null=True)
    airblue_agent_type = models.CharField(max_length=50, blank=True, null=True)
    airblue_service_target = models.CharField(max_length=50, blank=True, null=True)
    airblue_url = models.URLField(blank=True, null=True)
    # --- FLYDUBAI ---
    flydubai_link = models.URLField(blank=True, null=True)
    flydubai_client_id = models.CharField(max_length=100, blank=True, null=True)
    flydubai_client_secret = models.CharField(max_length=100, blank=True, null=True)
    flydubai_user_name = models.CharField(max_length=100, blank=True, null=True)
    flydubai_password = models.CharField(max_length=100, blank=True, null=True)
    flydubai_iata = models.CharField(max_length=20, blank=True, null=True)
    # --- TRAVELPORT ---
    travelport_username = models.CharField(max_length=100, blank=True, null=True)
    travelport_password = models.CharField(max_length=100, blank=True, null=True)
    travelport_target = models.CharField(max_length=100, blank=True, null=True)
    travelport_link1 = models.URLField(blank=True, null=True)
    travelport_link2 = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.service_name

    class Meta:
        verbose_name = "API Credential (Superadmin Only)"
        verbose_name_plural = "API Credentials (Superadmin Only)"

TYPE_CHOICES = [
    ('Flight', 'Flight'),('Visa', 'Visa'),('Hotel', 'Hotel'),('Insurance', 'Insurance'),
    ('Transfer', 'Transfer'),('Activity', 'Activity'),('Umrah', 'Umrah'),
]

class SuppliersRules(models.Model):
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    rule_description = models.TextField()

    def __str__(self):
        return f"{self.type} Rule"

class ResolvedRequests(models.Model):
    number = models.AutoField(primary_key=True)  # Auto-incrementing unique number
    date_time = models.DateTimeField(default=timezone.now)
    agent_name = models.CharField(max_length=100)
    user_detail = models.CharField(max_length=200)
    booking_id = models.CharField(max_length=100)
    status = models.CharField(max_length=50)
    request_type = models.CharField(max_length=100)
    description = models.TextField()
    call_center_staff = models.CharField(max_length=100)
    option = models.CharField(max_length=100, blank=True, null=True)  # Optional field

    def __str__(self):
        return f"Request #{self.number} - {self.status}"

    # Finance Models
User = get_user_model()


class FinanceAgents(models.Model):
    ...

# 👤 Agent

class AgentList(NewRegistration):
    class Meta:
        proxy = True
        verbose_name = "Agent List (Report)"
        verbose_name_plural = "Agent List (Reports)"

        
class AgentAccountStatement(models.Model):
    REPORT_TYPES = (
        ('ledger', 'Ledger Report'),('account', 'Account Statement'),
    )
    
    agent = models.ForeignKey('Agents', on_delete=models.CASCADE,related_name='statements',verbose_name="Agent")
    date_from = models.DateField(verbose_name="Date From")
    date_to = models.DateField(verbose_name="Date To")
    office = models.CharField(max_length=100, blank=True)
    
    add_sale_invoice = models.BooleanField(default=False, verbose_name="Add Sale Invoice")
    add_vouchers = models.BooleanField(default=False, verbose_name="Add Vouchers")
    add_credit_note = models.BooleanField(default=False, verbose_name="Add Credit Note")
    add_opening_balance = models.BooleanField(default=False, verbose_name="Add Opening Balance")
    without_discount_psf = models.BooleanField(default=False, verbose_name="Without Discount/PSF")
    
    report_type = models.CharField(max_length=20,choices=REPORT_TYPES,default='account',verbose_name="Report Type")
    
    def __str__(self):
        return f"{self.agent} - {self.date_from} to {self.date_to} ({self.get_report_type_display()})"

# 🚚 Suppliers
class SupplierList(models.Model):
    STATUS_CHOICES = [
        ('', 'Select Status'),('active', 'Active'),('inactive', 'Inactive'),
    ]
    
    status = models.CharField(max_length=10,choices=STATUS_CHOICES,default='',verbose_name="Supplier Reports - Status" )

    def __str__(self):
        return self.status


class AccountStatement(models.Model):
    # 📋 Supplier Reports (Date / Supplier / Aging Wise)
    supplier = models.CharField(max_length=100, blank=True)

    # Date range
    date_from = models.DateField(verbose_name="Date From", null=True, blank=True)
    date_to = models.DateField(verbose_name="Date To", null=True, blank=True)

    # Checkbox options
    add_sale_invoice = models.BooleanField(default=False, verbose_name="Add Sale Invoice")
    add_payment_voucher = models.BooleanField(default=False, verbose_name="Add Payment Voucher")
    add_credit_note = models.BooleanField(default=False, verbose_name="Add Credit Note")
    add_opening_balance = models.BooleanField(default=False, verbose_name="Add Opening Balance")
    supplier_all_services = models.BooleanField(default=False, verbose_name="Supplier All Services")
    with_sar = models.BooleanField(default=False, verbose_name="With SAR")


    def __str__(self):
        return f"{self.supplier} - {self.date_from} to {self.date_to}"


# 🧾 Sale
class DailySaleReport(models.Model):
    date = models.DateField()
    total_sales = models.DecimalField(max_digits=12, decimal_places=2)

class SaleReport(models.Model):
    invoice_no = models.CharField(max_length=50)
    agent = models.ForeignKey(AgentList, on_delete=models.SET_NULL, null=True)
    date = models.DateField()
    amount = models.DecimalField(max_digits=12, decimal_places=2)

class RefundReport(models.Model):
    booking_id = models.CharField(max_length=50)
    refund_amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField()

class TransactionalReport(models.Model):
    transaction_id = models.CharField(max_length=100)
    date = models.DateField()
    description = models.TextField()
    amount = models.DecimalField(max_digits=12, decimal_places=2)

class VisaReport(models.Model):
    visa_number = models.CharField(max_length=50)
    applicant_name = models.CharField(max_length=100)
    issued_date = models.DateField()

class GroupFlightManifest(models.Model):
    flight_code = models.CharField(max_length=20)
    departure_date = models.DateField()
    passenger_count = models.PositiveIntegerField()

class AirLinePLB(models.Model):
    airline = models.CharField(max_length=100)
    plb_amount = models.DecimalField(max_digits=12, decimal_places=2)
    month = models.DateField()

class AgentErrorFinding(models.Model):
    agent = models.ForeignKey(AgentList, on_delete=models.CASCADE)
    error_detail = models.TextField()
    date = models.DateField()

class SupplierErrorFinding(models.Model):
    supplier = models.ForeignKey(SupplierList, on_delete=models.CASCADE)
    error_detail = models.TextField()
    date = models.DateField()

class UmrahManifestView(models.Model):
    manifest_name = models.CharField(max_length=100)
    created_date = models.DateField()
    passenger_count = models.IntegerField()

class UmrahMomentReport(models.Model):
    date = models.DateField()
    moments = models.TextField()

# 📄 Vouchers
class AllVouchers(models.Model):
    voucher_no = models.CharField(max_length=50, unique=True)
    date = models.DateField()
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    agent = models.ForeignKey(AgentList, on_delete=models.SET_NULL, null=True)

class VoucherManualEntry(models.Model):
    VOUCHER_TYPE_CHOICES = [
        ('JOURNAL VOUCHER', 'Journal Voucher'),
    ]
    voucher_type = models.CharField(max_length=20,choices=VOUCHER_TYPE_CHOICES,default='JOURNAL VOUCHER',)
    voucher_date = models.DateField()
    account_no_or_description = models.CharField(max_length=100)
    description = models.TextField()
    debitor = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    creditor = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Journal Voucher - {self.account_no_or_description}"

class ManualInvoice(models.Model):
    SERVICE_TYPE_CHOICES = [
        ('Flight', 'Flight'),('Insurance', 'Insurance'),('Visa', 'Visa'),
        ('Hotel', 'Hotel'),('Transfer', 'Transfer'),('Activity', 'Activity'),
        ('Umrah Visa', 'Umrah Visa'),('General Invoice', 'General Invoice'),
    ]

    # common fields
    service_type = models.CharField(max_length=20, choices=SERVICE_TYPE_CHOICES, verbose_name='Service Type', default='Flight')
    customer = models.ForeignKey('AgentGroup', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Customer')
    supplier = models.ForeignKey('AddNewSupplier', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Supplier')
    invoice_date = models.DateField(verbose_name='Invoice Date', blank=True, null=True)
    remarks = models.TextField(blank=True, verbose_name='Remarks')
    total_customer_pkr = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='Total Customer (PKR)', blank=True, null=True)
    total_supplier_pkr = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='Total Supplier (PKR)', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # ---------------- FLIGHT ----------------
    pnr = models.CharField(max_length=20, blank=True, null=True, verbose_name='PNR')  # moved to replace document_no
    pax_type = models.CharField(max_length=10, choices=[('ADULT','ADULT'),('CHILD','CHILD'),('INFANT','INFANT')], blank=True, null=True)
    title = models.CharField(max_length=5, choices=[('MR','MR'),('MS','MS'),('MRS','MRS')], blank=True, null=True)
    first_name = models.CharField(max_length=50, blank=True, null=True)
    last_name = models.CharField(max_length=50, blank=True, null=True)
    passport_no = models.CharField(max_length=50, blank=True, null=True)
    ticket_no = models.CharField(max_length=50, blank=True, null=True, unique=True)
    ticket_class = models.CharField(max_length=50, blank=True, null=True)
    airline_code = models.CharField(max_length=10, blank=True, null=True)
    flight_number = models.CharField(max_length=20, blank=True, null=True)
    origin = models.CharField(max_length=50, blank=True, null=True)
    destination = models.CharField(max_length=50, blank=True, null=True)
    flight_date = models.DateField(blank=True, null=True)
    seat_or_baggage_info = models.CharField(max_length=100, blank=True, null=True)

    # FARE section
    equivalent_base_fare = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    s_psf_percent = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    s_gst_percent = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    s_sp_percent = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    s_wht_percent = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    c_psf_percent = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    c_gst_percent = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    c_sp_percent = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    c_wht_percent = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)

    # PAX-1 details
    pax_equivalent_base_fare = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    pax_s_psf = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    pax_s_gst = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    pax_s_sp = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    pax_s_wht = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    pax_c_psf = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    pax_c_gst = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    pax_c_sp = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    pax_c_wht = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)

    tax_name = models.CharField(max_length=20, blank=True, null=True, verbose_name='Tax e.g YQ')
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True, verbose_name='e.g 2000')

    # ---------------- VISA ----------------
    visa_country = models.CharField(max_length=50, blank=True, null=True, verbose_name='Country')
    visa_description = models.TextField(blank=True, null=True, verbose_name='Visa Description')
    visa_passenger_type = models.CharField(max_length=30,choices=[('Please Select Passenger Type','Please Select Passenger Type'), ('Adult','Adult'), ('Child','Child'), ('Infant','Infant')],default='Please Select Passenger Type',verbose_name='Passenger Type')
    visa_payable = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    visa_receivable = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    visa_complete_name = models.CharField(max_length=100, blank=True, null=True)
    visa_nationality = models.CharField(max_length=50, blank=True, null=True, verbose_name='Nationality')
    visa_passport_no = models.CharField(max_length=50, blank=True, null=True, verbose_name='Passport #')


    # ---------------- INSURANCE ----------------
    insurance_destination = models.CharField(max_length=50, blank=True, null=True, choices=[
        ('Schengen','Schengen'),('World Wide','World Wide'),('Rest Of World','Rest Of World')
    ])
    insurance_country = models.CharField(max_length=50, blank=True, null=True)
    insurance_duration = models.CharField(max_length=50, blank=True, null=True)
    insurance_plan_type = models.CharField(max_length=10, blank=True, null=True, choices=[
        ('Single','Single'),('Family','Family'),('Student','Student')
    ])
    insurance_travel_date = models.DateField(blank=True, null=True)
    insurance_payable = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    insurance_receivable = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    insurance_advance_tax = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    insurance_pax_type = models.CharField(max_length=10, choices=[('ADULT','ADULT'),('CHILD','CHILD'),('INFANT','INFANT')], blank=True, null=True)
    insurance_title = models.CharField(max_length=5, choices=[('MR','MR'),('MS','MS'),('MRS','MRS')], blank=True, null=True)
    insurance_first_name = models.CharField(max_length=50, blank=True, null=True)
    insurance_f_name = models.CharField(max_length=50, blank=True, null=True)
    insurance_last_name = models.CharField(max_length=50, blank=True, null=True)

    # ---------------- HOTEL ----------------
    total_rooms = models.CharField(max_length=10, blank=True, null=True, choices=[
        ('Room 1','Room 1'),('Room 2','Room 2'),('Room 3','Room 3'),('Room 4','Room 4')
    ])
    hotel_pax_type = models.CharField(max_length=10, choices=[('ADULT','ADULT'),('CHILD','CHILD'),('INFANT','INFANT')], blank=True, null=True)
    hotel_title = models.CharField(max_length=5, choices=[('MR','MR'),('MS','MS'),('MRS','MRS')], blank=True, null=True)
    hotel_first_name = models.CharField(max_length=50, blank=True, null=True)
    hotel_last_name = models.CharField(max_length=50, blank=True, null=True)

    hotel_name = models.CharField(max_length=100, blank=True, null=True)
    room_type = models.CharField(max_length=50, blank=True, null=True)
    board_type = models.CharField(max_length=50, blank=True, null=True)
    nationality = models.CharField(max_length=50, blank=True, null=True)
    check_in = models.DateField(blank=True, null=True)
    check_out = models.DateField(blank=True, null=True)
    curr_type = models.CharField(max_length=20, blank=True, null=True, choices=[
        ('Pak Rupee','Pak Rupee'),('Saudi Riyal','Saudi Riyal'),('British Pond','British Pond'),
        ('UAE Dihram','UAE Dihram'),('US Dollar','US Dollar')
    ])
    curr_pay = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    curr_rec = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    pkr_pay = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    pkr_rec = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    total = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    type_of_currency = models.CharField(max_length=20, blank=True, null=True)

    # ---------------- TRANSFER ----------------
    transfer_pax_type = models.CharField(max_length=10, choices=[('ADULT','ADULT'),('CHILD','CHILD'),('INFANT','INFANT')], blank=True, null=True)
    transfer_title = models.CharField(max_length=5, choices=[('MR','MR'),('MS','MS'),('MRS','MRS')], blank=True, null=True)
    transfer_first_name = models.CharField(max_length=50, blank=True, null=True)
    transfer_f_name = models.CharField(max_length=50, blank=True, null=True)
    transfer_last_name = models.CharField(max_length=50, blank=True, null=True)

    pickup_location = models.CharField(max_length=100, blank=True, null=True)
    dropoff_location = models.CharField(max_length=100, blank=True, null=True)
    pickup_date = models.DateField(blank=True, null=True)
    dropoff_date = models.DateField(blank=True, null=True)
    transfer_curr_type = models.CharField(max_length=20, blank=True, null=True, choices=[
        ('Pak Rupee','Pak Rupee'),('Saudi Riyal','Saudi Riyal'),('British Pond','British Pond'),
        ('UAE Dihram','UAE Dihram'),('US Dollar','US Dollar')
    ])
    transfer_curr_pay = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    transfer_curr_rec = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    transfer_pkr_pay = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    transfer_pkr_rec = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)

    # ---------------- ACTIVITY ----------------
    activity_pax_type = models.CharField(max_length=10, choices=[('ADULT','ADULT'),('CHILD','CHILD'),('INFANT','INFANT')], blank=True, null=True)
    activity_title = models.CharField(max_length=5, choices=[('MR','MR'),('MS','MS'),('MRS','MRS')], blank=True, null=True)
    activity_first_name = models.CharField(max_length=50, blank=True, null=True)
    activity_f_name = models.CharField(max_length=50, blank=True, null=True)
    activity_last_name = models.CharField(max_length=50, blank=True, null=True)
    activity_curr_type = models.CharField(max_length=20, blank=True, null=True, choices=[
        ('Pak Rupee','Pak Rupee'),('Saudi Riyal','Saudi Riyal'),('British Pond','British Pond'),
        ('UAE Dihram','UAE Dihram'),('US Dollar','US Dollar')
    ])
    activity_curr_pay = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    activity_curr_rec = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    activity_pkr_pay = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    activity_pkr_rec = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)

    activity_destination_city = models.CharField(max_length=100, blank=True, null=True)
    activity_tour_name = models.CharField(max_length=100, blank=True, null=True)
    activity_date = models.DateField(blank=True, null=True)

    # ---------------- UMRAH VISA ----------------
    umrah_country = models.CharField(max_length=20, blank=True, null=True, choices=[('Saudia','Saudia')])

    # ---------------- GENERAL INVOICE ----------------
    general_pax_type = models.CharField(max_length=10, choices=[('ADULT','ADULT'),('CHILD','CHILD'),('INFANT','INFANT')], blank=True, null=True)
    general_title = models.CharField(max_length=5, choices=[('MR','MR'),('MS','MS'),('MRS','MRS')], blank=True, null=True)
    general_first_name = models.CharField(max_length=50, blank=True, null=True)
    general_f_name = models.CharField(max_length=50, blank=True, null=True)
    general_last_name = models.CharField(max_length=50, blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    general_passport_no = models.CharField(max_length=50, blank=True, null=True)
    general_receivable = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    general_payable = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    general_description = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.service_type} - {self.customer} - {self.invoice_date}"
    def save(self, *args, **kwargs):
        if self.service_type == 'Flight':
            base = self.equivalent_base_fare or 0
            tax = self.tax_amount or 0
            self.total_customer_pkr = base + tax
            self.total_supplier_pkr = base
        elif self.service_type == 'Insurance':
            self.total_customer_pkr = (self.insurance_receivable or 0) + (self.insurance_advance_tax or 0)
            self.total_supplier_pkr = self.insurance_payable or 0
        elif self.service_type == 'Hotel':
            self.total_customer_pkr = self.pkr_rec or 0
            self.total_supplier_pkr = self.pkr_pay or 0
        elif self.service_type == 'Transfer':
            self.total_customer_pkr = self.transfer_pkr_rec or 0
            self.total_supplier_pkr = self.transfer_pkr_pay or 0
        elif self.service_type == 'Activity':
            self.total_customer_pkr = self.activity_pkr_rec or 0
            self.total_supplier_pkr = self.activity_pkr_pay or 0
        elif self.service_type == 'General Invoice':
            self.total_customer_pkr = self.general_receivable or 0
            self.total_supplier_pkr = self.general_payable or 0
        else:
            self.total_customer_pkr = 0
            self.total_supplier_pkr = 0

        super().save(*args, **kwargs)

class ManualCredit(models.Model):
    reference = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    reason = models.TextField()

class InvoiceLogs(models.Model):
    invoice_no = models.CharField(max_length=50)
    action = models.CharField(max_length=100)
    performed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

# 📘 Accounts
class ChartofAccount(models.Model):
    code = models.CharField(max_length=20, unique=True)
    title = models.CharField(max_length=100)
    type = models.CharField(max_length=50)

class JournalLedger(models.Model):
    account = models.ForeignKey(ChartofAccount, on_delete=models.CASCADE)
    date = models.DateField()
    debit = models.DecimalField(max_digits=12, decimal_places=2)
    credit = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.TextField()

class TrialBalance(models.Model):
    account = models.ForeignKey(ChartofAccount, on_delete=models.CASCADE)
    opening_balance = models.DecimalField(max_digits=12, decimal_places=2)
    closing_balance = models.DecimalField(max_digits=12, decimal_places=2)

class BalanceSheet(models.Model):
    title = models.CharField(max_length=100)
    date = models.DateField()
    total_assets = models.DecimalField(max_digits=15, decimal_places=2)
    total_liabilities = models.DecimalField(max_digits=15, decimal_places=2)

class ProfitLoss(models.Model):
    period_start = models.DateField()
    period_end = models.DateField()
    revenue = models.DecimalField(max_digits=15, decimal_places=2)
    expenses = models.DecimalField(max_digits=15, decimal_places=2)

class OpeningBalance(models.Model):
    account = models.ForeignKey(ChartofAccount, on_delete=models.CASCADE)
    date = models.DateField()
    balance = models.DecimalField(max_digits=12, decimal_places=2)

class AssetsStatement(models.Model):
    asset_name = models.CharField(max_length=100)
    value = models.DecimalField(max_digits=15, decimal_places=2)
    acquisition_date = models.DateField()

class ExpenseStatement(models.Model):
    expense_name = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField()

# 🏛️ Bank Book
class BankCash(models.Model):
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=50, choices=[("Bank", "Bank"), ("Cash", "Cash")])
    balance = models.DecimalField(max_digits=15, decimal_places=2)

class AddChequeBook(models.Model):
    bank = models.ForeignKey(BankCash, on_delete=models.CASCADE)
    start_number = models.PositiveIntegerField()
    end_number = models.PositiveIntegerField()
    issue_date = models.DateField()

    # ----------------------------
    # Office Profile Models
    # ----------------------------

class AgencyData(models.Model):
    # Office Information
    office_name = models.CharField(max_length=100, default='Al Namal Travel Aviations')
    official_company_name = models.CharField(max_length=100, default='Al Namal Travel Aviations')
    office_id = models.CharField(max_length=20, default='TA-1')
    key_account_manager = models.CharField(max_length=50, default='Admin')
    
    # Logo, Preloader, and Fav Icon
    office_logo = models.ImageField(upload_to='office_logos/', null=True, blank=True)
    background_image = models.ImageField(upload_to='background_images/', null=True, blank=True)
    site_pre_loader = models.ImageField(upload_to='site_pre_loaders/', null=True, blank=True)
    flight_search_pre_loader = models.ImageField(upload_to='flight_search_pre_loaders/', null=True, blank=True)
    fav_icon = models.ImageField(upload_to='fav_icons/', null=True, blank=True)
    
    # App Footer Details
    app_footer_text = models.CharField(max_length=150, default='Al Namal Travel Aviations')
    first_color = models.CharField(max_length=8, default='#388dd6')
    second_color = models.CharField(max_length=8, default='#05345d')
    
    # General Manager Information
    general_manager_title = models.CharField(max_length=10, default='MR')
    general_manager_first_name = models.CharField(max_length=50, default='Hafiz')
    general_manager_last_name = models.CharField(max_length=50, default='Rahan')
    general_manager_email = models.EmailField(default='alnamaltravel@gmail.com')
    general_manager_phone = models.CharField(max_length=15, default='03077777812')
    
    # Registration and Company Details
    registration_number = models.CharField(max_length=50, blank=True)
    tax_trn_number = models.CharField(max_length=50, blank=True)
    country = models.CharField(max_length=50, default='Pakistan')
    city = models.CharField(max_length=50, default='Narowal')
    zip_code = models.CharField(max_length=10, blank=True)
    address = models.CharField(max_length=255, default='Near Chamman Ice Cream Circular Road, Narowal')
    company_url = models.URLField(default='https://namaltrip.com/')
    company_email = models.EmailField(default='ticketing@alnamaltravel.com')
    office_number = models.CharField(max_length=15, default='03077777812')
    emergency_phone_number = models.CharField(max_length=15, default='03077777812')
    skype_id = models.CharField(max_length=50, default='ALNAMAL')

    def __str__(self):
        return self.office_name

class Documents(models.Model):
    document_title = models.CharField(max_length=100)
    document_file = models.FileField(upload_to='agency_documents/', null=True, blank=True)

    def __str__(self):
        return self.document_title

class UserLevel(models.Model):
    level_name = models.CharField(max_length=100)

    # Boolean fields to represent access to various pages
    can_access_dashboard = models.BooleanField(default=False)
    can_access_search = models.BooleanField(default=False)
    can_access_booking = models.BooleanField(default=False)
    can_access_bookings = models.BooleanField(default=False)
    can_access_umrah_booking = models.BooleanField(default=False)
    can_access_request = models.BooleanField(default=False)
    can_access_flight_request = models.BooleanField(default=False)
    can_access_umrah_request = models.BooleanField(default=False)
    can_access_hotel_request = models.BooleanField(default=False)
    can_access_transfer_request = models.BooleanField(default=False)
    can_access_office_profile = models.BooleanField(default=False)
    can_access_office_data = models.BooleanField(default=False)
    can_access_documents = models.BooleanField(default=False)
    can_access_user_level = models.BooleanField(default=False)
    can_access_user = models.BooleanField(default=False)
    can_access_voucher_design = models.BooleanField(default=False)
    can_access_invoice_design = models.BooleanField(default=False)
    can_access_b2b_setting = models.BooleanField(default=False)
    can_access_add_new_supplier = models.BooleanField(default=False)
    can_access_visa_countries = models.BooleanField(default=False)
    can_access_visa_type = models.BooleanField(default=False)
    can_access_visa_requirements = models.BooleanField(default=False)
    can_access_visa_terms_conditions = models.BooleanField(default=False)
    can_access_umrah_hotel_insertion = models.BooleanField(default=False)
    can_access_umrah_transfer_type_insertion = models.BooleanField(default=False)
    can_access_agent_categories = models.BooleanField(default=False)
    can_access_agent_group = models.BooleanField(default=False)
    can_access_agents = models.BooleanField(default=False)
    can_access_bank_details = models.BooleanField(default=False)
    can_access_add_role = models.BooleanField(default=False)
    can_access_new_agency_registration = models.BooleanField(default=False)
    can_access_agent_pricing = models.BooleanField(default=False)
    can_access_add_airline = models.BooleanField(default=False)
    can_access_add_flight_group = models.BooleanField(default=False)
    can_access_add_flash_news = models.BooleanField(default=False)
    can_access_make_payment = models.BooleanField(default=False)
    can_access_umrah_make_payment = models.BooleanField(default=False)
    can_access_receipts = models.BooleanField(default=False)
    can_access_collection = models.BooleanField(default=False)
    can_access_admin_unpaid_voucher = models.BooleanField(default=False)
    can_access_admin_paid_voucher = models.BooleanField(default=False)
    can_access_home_slider = models.BooleanField(default=False)
    can_access_supplier_rules = models.BooleanField(default=False)
    can_access_finance_reporting = models.BooleanField(default=False)
    can_access_agents_list_data = models.BooleanField(default=False)
    can_access_agent_account_statement = models.BooleanField(default=False)
    can_access_supplier_account_statement = models.BooleanField(default=False)
    can_access_daily_sale = models.BooleanField(default=False)
    can_access_all_vouchers_statement = models.BooleanField(default=False)
    can_access_voucher_entry = models.BooleanField(default=False)
    can_access_balance_sheet = models.BooleanField(default=False)
    can_access_bank_and_cash_statement = models.BooleanField(default=False)
    can_access_add_cheque_book = models.BooleanField(default=False)
    can_access_chart_of_accounts = models.BooleanField(default=False)
    can_access_general_ledger = models.BooleanField(default=False)
    can_access_profit_loss = models.BooleanField(default=False)
    can_access_trial_balance = models.BooleanField(default=False)
    can_access_flight_groups = models.BooleanField(default=False)
    can_access_circular = models.BooleanField(default=False)
    can_access_opening_balance = models.BooleanField(default=False)
    can_access_add_page = models.BooleanField(default=False)
    can_access_delete_voucher = models.BooleanField(default=False)
    can_access_sale_report_view = models.BooleanField(default=False)
    can_access_sale_report = models.BooleanField(default=False)
    can_access_refund_report_view = models.BooleanField(default=False)
    can_access_refund_report = models.BooleanField(default=False)
    can_access_transactional_report_view = models.BooleanField(default=False)
    can_access_transactional_report = models.BooleanField(default=False)
    can_access_resolved_requests = models.BooleanField(default=False)
    can_access_visa_report_view = models.BooleanField(default=False)
    can_access_visa_report = models.BooleanField(default=False)
    can_access_group_flight_manifest_view = models.BooleanField(default=False)
    can_access_flight_group_report = models.BooleanField(default=False)
    can_access_corporate_payment = models.BooleanField(default=False)
    can_access_new_corporate = models.BooleanField(default=False)
    can_access_collection_agent = models.BooleanField(default=False)
    can_access_airline_report_view = models.BooleanField(default=False)
    can_access_airline_report = models.BooleanField(default=False)
    can_access_database_backup = models.BooleanField(default=False)
    can_access_supplier_error_finding_report = models.BooleanField(default=False)
    can_access_agent_error_finding_report = models.BooleanField(default=False)
    can_access_print_asset_statement = models.BooleanField(default=False)
    can_access_expanse_statement = models.BooleanField(default=False)
    can_access_currency = models.BooleanField(default=False)
    can_access_invoice_logs = models.BooleanField(default=False)
    can_access_umrah_visa_supplier = models.BooleanField(default=False)
    can_access_umrah_manifest_view = models.BooleanField(default=False)
    can_access_umrah_manifest_report = models.BooleanField(default=False)
    can_access_manual_invoice = models.BooleanField(default=False)
    can_access_manual_credit = models.BooleanField(default=False)
    can_access_voucher_entry = models.BooleanField(default=False)
    can_access_home_view_setting = models.BooleanField(default=False)
    can_access_supplier_error_finding_report_view = models.BooleanField(default=False)
    can_access_agent_error_finding_report_view = models.BooleanField(default=False)
    can_access_agent_payment = models.BooleanField(default=False)
    can_access_apis = models.BooleanField(default=False)

    def __str__(self):
        return self.level_name

class UserAccessLevel(models.TextChoices):
    ADMIN = 'Admin', 'Admin'
    GM = 'G manager', 'G manager'
    CALL_CENTER = 'Call center', 'Call center'
    ACCOUNTANT = 'Accountant', 'Accountant'
    FINANCE_MANAGER = 'Finance Manager', 'Finance Manager'
    TRAVEL_CONSULTANT = 'Travel Consultant', 'Travel Consultant'
    UMRAH_AL_NAMAL = 'Umrah Al Namal', 'Umrah Al Namal'

class Users(models.Model):
    title_choices = [
        ('MR', 'Mr'),('MS', 'Ms'),('MRS', 'Mrs'),
    ]

    title = models.CharField(max_length=3, choices=title_choices)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=200)
    repeat_password = models.CharField(max_length=200)
    mobile = models.CharField(max_length=15)
    phone = models.CharField(max_length=15, null=True, blank=True)
    skype_id = models.CharField(max_length=100, null=True, blank=True)
    access_level = models.CharField(max_length=20,choices=UserAccessLevel.choices,default=UserAccessLevel.GM)
    # Permissions as checkboxes
    issue_ticket = models.BooleanField(default=False)
    edit_voucher = models.BooleanField(default=False)
    reissue_ticket = models.BooleanField(default=False)
    request_change = models.BooleanField(default=False)
    umrah_edit = models.BooleanField(default=False)
    flight = models.BooleanField(default=False)
    flight_group = models.BooleanField(default=False)
    visa = models.BooleanField(default=False)
    hotel = models.BooleanField(default=False)
    transfer = models.BooleanField(default=False)
    activity = models.BooleanField(default=False)
    general = models.BooleanField(default=False)
    view_manager_agent = models.BooleanField(default=False)
    deposit_slip_process = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.access_level})"


class HomeViewSetting(models.Model):
    setting_name = models.CharField(max_length=100)
# ==========================
# 💳 Payment
# ==========================
class MakePayment(models.Model):
    PAYMENT_TYPE_CHOICES = [('supplier', 'Supplier'), ('customer', 'Customer')]
    payment_type = models.CharField(max_length=20, choices=PAYMENT_TYPE_CHOICES, null=True, blank=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    supplier = models.ForeignKey('AddNewSupplier', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Supplier')
    company = models.ForeignKey('NewAgencyRegistration', on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Company')
    created_at = models.DateTimeField(default=timezone.now, blank=True)

    def __str__(self):
        if self.payment_type == 'supplier' and self.supplier:
            return f"Supplier Payment - {self.supplier.supplier_name} ({self.amount})"
        elif self.payment_type == 'customer' and self.company:
            return f"Customer Payment - {self.company.official_company_name} ({self.amount})"
        return f"Payment ({self.amount or 0})"

class CorporatePayment(models.Model):
    company = models.ForeignKey('NewAgencyRegistration',on_delete=models.CASCADE,limit_choices_to={'office_type': 'corporate'},verbose_name="Company *",null=True,blank=True)
    amount = models.DecimalField(max_digits=12,decimal_places=2,verbose_name="Amount *",null=True,blank=True)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Top Up Date", null=True, blank=True)

    class Meta:
        verbose_name = "Top Up Amount"
        verbose_name_plural = "Top Up Amounts"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.company.official_company_name} - {self.amount}"

class AgentPayment(models.Model): 
    company = models.ForeignKey('NewAgencyRegistration',on_delete=models.CASCADE,limit_choices_to={'office_type': 'corporate'},verbose_name="Company *",null=True,blank=True)
    amount = models.DecimalField(max_digits=12,decimal_places=2,verbose_name="Amount *",null=True,blank=True)
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Top Up Date", null=True, blank=True)

    class Meta:
        verbose_name = "Top Up Amount"
        verbose_name_plural = "Top Up Amounts"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.company.official_company_name} - {self.amount}"

class Receipt(models.Model):
    payment_id = models.ForeignKey('CorporatePayment', on_delete=models.CASCADE, null=True, blank=True)
    date = models.DateField(null=True, blank=True)
    office = models.ForeignKey('NewAgencyRegistration', on_delete=models.CASCADE, null=True, blank=True)
    view_statement = models.FileField(upload_to='receipts/statements/', blank=True, null=True, verbose_name="View Statement")
    view_deposit_slip = models.FileField(upload_to='receipts/deposit_slips/', blank=True, null=True, verbose_name="View Deposit Slip")
    status_by_bank = models.CharField(max_length=50, choices=[('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected')], default='pending', verbose_name="Status By Bank")
    amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, verbose_name="Amount")
    bank = models.CharField(max_length=100, null=True, blank=True, verbose_name="Bank")
    bank_receipt_no = models.CharField(max_length=100, null=True, blank=True, verbose_name="Bank Receipt / IBFT #")
    bank_receipt_img = models.ImageField(upload_to='bank_receipts/',null=True,blank=True,verbose_name="Upload Bank Receipt / IBFT Image")
    receipt_file = models.FileField(upload_to='receipts/files/', blank=True, null=True, verbose_name="Receipts")
    created_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        verbose_name = "Receipt"
        verbose_name_plural = "Receipts"
        ordering = ['-date']

    def __str__(self):
        return f"{self.payment_id} - {self.office.official_company_name} - {self.amount}"

class UnpaidVoucher(models.Model):
    datetime = models.DateTimeField(auto_now_add=True, null=True, blank=True, verbose_name="Date / Time")
    SUPPLIER_CUSTOMER_CHOICES = [('supplier', 'Supplier'), ('customer', 'Customer')]
    party_type = models.CharField(max_length=10, choices=SUPPLIER_CUSTOMER_CHOICES, null=True, blank=True, verbose_name="Supplier / Customer")
    party_name = models.CharField(max_length=255, null=True, blank=True, verbose_name="Supplier / Customer Name")
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name="Amount")
    STATUS_CHOICES = [('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected')]
    status_by_bank = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="Status By Bank")
    deposit_image = models.ImageField(upload_to='deposits/', null=True, blank=True, verbose_name="Deposit Image")

    def __str__(self):
        return f"{self.party_name} - {self.amount}"

class PaidVoucher(models.Model): 
    pass


# ==========================
# 🎯 Promotions
# ==========================
class AddFlashNews(models.Model): 
    pass

class FlightGroups(models.Model): 
    total_seats = models.PositiveIntegerField(null=True, blank=True, verbose_name="Total Seats *")
    supplier = models.ForeignKey('AddNewSupplier',limit_choices_to={'supplier_category': 'Flights'},on_delete=models.SET_NULL,null=True,blank=True,verbose_name="Select Supplier *")
    GROUP_TYPE_CHOICES = [('Umrah', 'Umrah'), ('Regular', 'Regular')]
    group_type = models.CharField(max_length=10, choices=GROUP_TYPE_CHOICES, null=True, blank=True, verbose_name="Group Type *")
    pnr = models.CharField(max_length=50, null=True, blank=True, verbose_name="PNR *")
    PASSENGER_TYPE_CHOICES = [('Adult', 'Adult'), ('Child', 'Child'), ('Infant', 'Infant')]
    passenger_type = models.CharField(max_length=10, choices=PASSENGER_TYPE_CHOICES, null=True, blank=True, verbose_name="Passenger Type *")
    price_per_passenger = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, verbose_name="Price / Passenger *")
    supplier_pay_bill = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, verbose_name="Supplier Pay Bill *")
    flight_code = models.CharField(max_length=10, null=True, blank=True, verbose_name="Flight *")
    flight_number = models.CharField(max_length=10, null=True, blank=True, verbose_name="Flight Number *")
    origin = models.CharField(max_length=50, null=True, blank=True, verbose_name="Origin *")
    destination = models.CharField(max_length=50, null=True, blank=True, verbose_name="Destination *")
    departure_date = models.DateField(null=True, blank=True, verbose_name="Departure Date *")
    departure_time = models.TimeField(null=True, blank=True, verbose_name="Departure Time *")
    arrival_date = models.DateField(null=True, blank=True, verbose_name="Arrival Date *")
    arrival_time = models.TimeField(null=True, blank=True, verbose_name="Arrival Time *")
    baggage_info = models.CharField(max_length=255, null=True, blank=True, verbose_name="Baggage Info *")

    def __str__(self):
        return f"{self.group_name or 'No Name'} | {self.pnr or 'No PNR'} | {self.supplier.supplier_name if self.supplier else 'No Supplier'}"

class Circular(models.Model): 
    pass

class FlyDubaiPromotions(models.Model): 
    pass


# ==========================
# 🛂 Visa
# ==========================
class Countries(models.Model): 
    pass

class VisaType(models.Model): 
    pass

class Requirements(models.Model): 
    pass

class TermsCondition(models.Model): 
    pass


# ==========================
# 🕋 Umrah
# ==========================
class Hotel(models.Model): 
    pass

class Transfer(models.Model): 
    pass

class VisaSupplier(models.Model): 
    pass

class TransferSupplier(models.Model): 
    pass

class HotelRoomType(models.Model): 
    pass

class UmrahHotelRates(models.Model): 
    pass


# ==========================
# 📝 New Registration
# ==========================
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.core.validators import RegexValidator
import random
import string

# models.py (add this)

from django.contrib.auth.models import BaseUserManager

class NewAgencyRegistrationManager(BaseUserManager):
    def create_user(self, email, first_name, last_name, office_name, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        if not first_name:
            raise ValueError('The First Name field must be set')
        if not last_name:
            raise ValueError('The Last Name field must be set')
        if not office_name:
            raise ValueError('The Office Name field must be set')

        email = self.normalize_email(email)
        user = self.model(
            email=email,
            first_name=first_name,
            last_name=last_name,
            office_name=office_name,
            **extra_fields
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, first_name, last_name, office_name, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, first_name, last_name, office_name, password, **extra_fields)

class NewAgencyRegistration(AbstractBaseUser, PermissionsMixin):
    # === ALL CHOICES (FULLY INCLUDED) ===
    AUTHORIZED_BY_CHOICES = [
        ('hafiz_rehan', 'Hafiz Rehan'),
    ]

    OFFICE_TYPE_CHOICES = [
        ('travel_agent', 'Travel Agent'), 
        ('office', 'Office'), 
        ('corporate', 'Corporate'),
        ('ta', 'TA'), 
        ('travel_consultant', 'Travel Consultant'),
    ]

    KAM_CHOICES = [
        ('hafiz_rehan', 'Hafiz Rehan'), 
        ('usama_shaukat', 'Usama Shaukat'), 
        ('arshad_ali', 'Arshad Ali'),
        ('abrar_ilahi', 'Abrar Ilahi'), 
        ('ali_raza', 'Ali Raza'), 
        ('ali_hussain', 'Ali Hussain'),
        ('phone', 'Phone'), 
        ('kanwal_azam', 'Kanwal Azam'), 
        ('arooj_tariq', 'Arooj Tariq'),
        ('tooba_arif', 'Tooba Arif'), 
        ('aiman_afzal', 'Aiman Afzal'), 
        ('saima_saman', 'Saima Saman'),
        ('umer_ashraf', 'Umer Ashraf'), 
        ('muhammad_fiaz', 'Muhammad Fiaz'), 
        ('faiqa_komal', 'Faiqa Komal'),
    ]

    TITLE_CHOICES = [
        ('mr', 'MR'), 
        ('ms', 'MS'), 
        ('mrs', 'MRS'),
    ]

    PAYMENT_TYPE_CHOICES = [
        ('credit', 'Credit'),
    ]

    COUNTRY_CHOICES = [
        ('Afghanistan', 'Afghanistan'), ('Albania', 'Albania'), ('Algeria', 'Algeria'), ('Andorra', 'Andorra'),
        ('Angola', 'Angola'), ('Antigua and Barbuda', 'Antigua and Barbuda'), ('Argentina', 'Argentina'),
        ('Armenia', 'Armenia'), ('Australia', 'Australia'), ('Austria', 'Austria'), ('Azerbaijan', 'Azerbaijan'),
        ('Bahamas', 'Bahamas'), ('Bahrain', 'Bahrain'), ('Bangladesh', 'Bangladesh'), ('Barbados', 'Barbados'),
        ('Belarus', 'Belarus'), ('Belgium', 'Belgium'), ('Belize', 'Belize'), ('Benin', 'Benin'), ('Bhutan', 'Bhutan'),
        ('Bolivia', 'Bolivia'), ('Bosnia and Herzegovina', 'Bosnia and Herzegovina'), ('Botswana', 'Botswana'),
        ('Brazil', 'Brazil'), ('Brunei', 'Brunei'), ('Bulgaria', 'Bulgaria'), ('Burkina Faso', 'Burkina Faso'),
        ('Burundi', 'Burundi'), ('Cambodia', 'Cambodia'), ('Cameroon', 'Cameroon'), ('Canada', 'Canada'),
        ('Cape Verde', 'Cape Verde'), ('Central African Republic', 'Central African Republic'), ('Chad', 'Chad'),
        ('Chile', 'Chile'), ('China', 'China'), ('Colombia', 'Colombia'), ('Comoros', 'Comoros'),
        ('Congo (Brazzaville)', 'Congo (Brazzaville)'), ('Congo (Kinshasa)', 'Congo (Kinshasa)'),
        ('Costa Rica', 'Costa Rica'), ('Croatia', 'Croatia'), ('Cuba', 'Cuba'), ('Cyprus', 'Cyprus'),
        ('Czech Republic', 'Czech Republic'), ('Denmark', 'Denmark'), ('Djibouti', 'Djibouti'), ('Dominica', 'Dominica'),
        ('Dominican Republic', 'Dominican Republic'), ('Ecuador', 'Ecuador'), ('Egypt', 'Egypt'),
        ('El Salvador', 'El Salvador'), ('Equatorial Guinea', 'Equatorial Guinea'), ('Eritrea', 'Eritrea'),
        ('Estonia', 'Estonia'), ('Eswatini', 'Eswatini'), ('Ethiopia', 'Ethiopia'), ('Fiji', 'Fiji'),
        ('Finland', 'Finland'), ('France', 'France'), ('Gabon', 'Gabon'), ('Gambia', 'Gambia'), ('Georgia', 'Georgia'),
        ('Germany', 'Germany'), ('Ghana', 'Ghana'), ('Greece', 'Greece'), ('Grenada', 'Grenada'),
        ('Guatemala', 'Guatemala'), ('Guinea', 'Guinea'), ('Guinea-Bissau', 'Guinea-Bissau'), ('Guyana', 'Guyana'),
        ('Haiti', 'Haiti'), ('Honduras', 'Honduras'), ('Hungary', 'Hungary'), ('Iceland', 'Iceland'),
        ('India', 'India'), ('Indonesia', 'Indonesia'), ('Iran', 'Iran'), ('Iraq', 'Iraq'), ('Ireland', 'Ireland'),
        ('Israel', 'Israel'), ('Italy', 'Italy'), ('Jamaica', 'Jamaica'), ('Japan', 'Japan'), ('Jordan', 'Jordan'),
        ('Kazakhstan', 'Kazakhstan'), ('Kenya', 'Kenya'), ('Kiribati', 'Kiribati'), ('Korea (North)', 'Korea (North)'),
        ('Korea (South)', 'Korea (South)'), ('Kuwait', 'Kuwait'), ('Kyrgyzstan', 'Kyrgyzstan'), ('Laos', 'Laos'),
        ('Latvia', 'Latvia'), ('Lebanon', 'Lebanon'), ('Lesotho', 'Lesotho'), ('Liberia', 'Liberia'), ('Libya', 'Libya'),
        ('Liechtenstein', 'Liechtenstein'), ('Lithuania', 'Lithuania'), ('Luxembourg', 'Luxembourg'),
        ('Madagascar', 'Madagascar'), ('Malawi', 'Malawi'), ('Malaysia', 'Malaysia'), ('Maldives', 'Maldives'),
        ('Mali', 'Mali'), ('Malta', 'Malta'), ('Marshall Islands', 'Marshall Islands'), ('Mauritania', 'Mauritania'),
        ('Mauritius', 'Mauritius'), ('Mexico', 'Mexico'), ('Micronesia', 'Micronesia'), ('Moldova', 'Moldova'),
        ('Monaco', 'Monaco'), ('Mongolia', 'Mongolia'), ('Montenegro', 'Montenegro'), ('Morocco', 'Morocco'),
        ('Mozambique', 'Mozambique'), ('Myanmar', 'Myanmar'), ('Namibia', 'Namibia'), ('Nauru', 'Nauru'),
        ('Nepal', 'Nepal'), ('Netherlands', 'Netherlands'), ('New Zealand', 'New Zealand'), ('Nicaragua', 'Nicaragua'),
        ('Niger', 'Niger'), ('Nigeria', 'Nigeria'), ('Norway', 'Norway'), ('Oman', 'Oman'), ('Pakistan', 'Pakistan'),
        ('Palau', 'Palau'), ('Panama', 'Panama'), ('Papua New Guinea', 'Papua New Guinea'), ('Paraguay', 'Paraguay'),
        ('Peru', 'Peru'), ('Philippines', 'Philippines'), ('Poland', 'Poland'), ('Portugal', 'Portugal'),
        ('Qatar', 'Qatar'), ('Romania', 'Romania'), ('Russia', 'Russia'), ('Rwanda', 'Rwanda'),
        ('Saint Kitts and Nevis', 'Saint Kitts and Nevis'), ('Saint Lucia', 'Saint Lucia'),
        ('Saint Vincent and the Grenadines', 'Saint Vincent and the Grenadines'), ('Samoa', 'Samoa'),
        ('San Marino', 'San Marino'), ('Sao Tome and Principe', 'Sao Tome and Principe'), ('Saudi Arabia', 'Saudi Arabia'),
        ('Senegal', 'Senegal'), ('Serbia', 'Serbia'), ('Seychelles', 'Seychelles'), ('Sierra Leone', 'Sierra Leone'),
        ('Singapore', 'Singapore'), ('Slovakia', 'Slovakia'), ('Slovenia', 'Slovenia'), ('Solomon Islands', 'Solomon Islands'),
        ('Somalia', 'Somalia'), ('South Africa', 'South Africa'), ('South Sudan', 'South Sudan'), ('Spain', 'Spain'),
        ('Sri Lanka', 'Sri Lanka'), ('Sudan', 'Sudan'), ('Suriname', 'Suriname'), ('Sweden', 'Sweden'),
        ('Switzerland', 'Switzerland'), ('Syria', 'Syria'), ('Taiwan', 'Taiwan'), ('Tajikistan', 'Tajikistan'),
        ('Tanzania', 'Tanzania'), ('Thailand', 'Thailand'), ('Timor-Leste', 'Timor-Leste'), ('Togo', 'Togo'),
        ('Tonga', 'Tonga'), ('Trinidad and Tobago', 'Trinidad and Tobago'), ('Tunisia', 'Tunisia'), ('Turkey', 'Turkey'),
        ('Turkmenistan', 'Turkmenistan'), ('Tuvalu', 'Tuvalu'), ('Uganda', 'Uganda'), ('Ukraine', 'Ukraine'),
        ('United Arab Emirates', 'United Arab Emirates'), ('United Kingdom', 'United Kingdom'),
        ('United States', 'United States'), ('Uruguay', 'Uruguay'), ('Uzbekistan', 'Uzbekistan'), ('Vanuatu', 'Vanuatu'),
        ('Vatican City', 'Vatican City'), ('Venezuela', 'Venezuela'), ('Vietnam', 'Vietnam'), ('Yemen', 'Yemen'),
        ('Zambia', 'Zambia'), ('Zimbabwe', 'Zimbabwe'),
    ]

    # === FIELDS ===
    agent_group = models.ForeignKey('AgentGroup', on_delete=models.PROTECT, related_name='agencies')

    authorized_by = models.CharField(max_length=50, choices=AUTHORIZED_BY_CHOICES)
    office_type = models.CharField(max_length=50, choices=OFFICE_TYPE_CHOICES)
    key_account_manager = models.CharField(max_length=50, choices=KAM_CHOICES)
    payment_type = models.CharField(max_length=20, choices=PAYMENT_TYPE_CHOICES)

    office_name = models.CharField(max_length=25)
    official_company_name = models.CharField(max_length=25)
    office_id = models.CharField(max_length=20, unique=True)

    title = models.CharField(max_length=10, choices=TITLE_CHOICES)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, blank=True, null=True)

    registration_number = models.CharField(max_length=50, blank=True, null=True)
    tax_number = models.CharField(max_length=50, blank=True, null=True)
    country = models.CharField(max_length=50, choices=COUNTRY_CHOICES)
    city = models.CharField(max_length=50)
    zip_code = models.CharField(max_length=10, blank=True, null=True)
    address = models.TextField()

    company_url = models.URLField(blank=True, null=True)
    official_email = models.EmailField(blank=True, null=True)
    office_number = models.CharField(
        max_length=10,
        validators=[RegexValidator(r'^\d{10}$', '10 digits only')]
    )
    emergency_phone_number = models.CharField(
        max_length=10,
        validators=[RegexValidator(r'^\d{10}$', '10 digits only')]
    )
    skype_id = models.CharField(max_length=50, blank=True, null=True)

    customer_name = models.CharField(
        max_length=20,
        unique=True,
        editable=False,
        null=True,
        blank=True
    )

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    groups = models.ManyToManyField(
        'auth.Group',
        related_name='newagency_groups',
        blank=True
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='newagency_perms',
        blank=True
    )

    # === AUTH CONFIG ===
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name', 'office_name']
    objects = NewAgencyRegistrationManager()

    # === METHODS ===
    def __str__(self):
        return f"{self.office_name} - {self.official_company_name}"

    def _generate_customer_name(self):
        while True:
            suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
            name = f"CUST-{suffix}"
            if not NewAgencyRegistration.objects.filter(customer_name=name).exists():
                return name

    def save(self, *args, **kwargs):
        if not self.pk and not self.customer_name:
            self.customer_name = self._generate_customer_name()
        super().save(*args, **kwargs)
    
class NewCorporateRegistration(models.Model): 
    pass

ManualInvoice