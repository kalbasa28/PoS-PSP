import uuid
from django.contrib.auth.hashers import make_password, check_password
from django.db import models

class Employee(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    # Solves a bootstrap problem
    business_id = models.UUIDField(null=True, blank=True)
    
    username = models.CharField(max_length=150, unique=True)
    password_hash = models.CharField(max_length=255)
    
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    email = models.EmailField()
    phone_number = models.CharField(max_length=20)

    employed_from = models.DateField()
    employed_to = models.DateField(null=True, blank=True)

    role = models.CharField(max_length=50, choices=[
        ('employee', 'Employee'),
        ('manager', 'Manager'),
        ('owner', 'Owner'),
        ('superadmin', 'Superadmin')
    ], default='employee')
    
    token_version = models.IntegerField(default=0)

    def set_password(self, raw_password):
        self.password_hash = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password_hash)
