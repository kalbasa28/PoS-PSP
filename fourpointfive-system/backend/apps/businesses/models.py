import uuid
from apps.employees.models import Employee
from django.db import models

class BusinessInfo(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    name = models.CharField(max_length=255)
    address = models.CharField(max_length=255)
    email = models.EmailField()
    company_code = models.CharField(max_length=100)
    website = models.CharField(max_length=255, null=True, blank=True)
    phone_number = models.CharField(max_length=50)
    vat_code = models.CharField(max_length=100, null=True, blank=True)
    postal_code = models.CharField(max_length=50)
    country = models.CharField(max_length=100)

    # Should this be Employee or just uuid? In OpenAPI specification it says uuid but for Employee who owns this business
    #owner_id = models.ForeignKey(Employee, on_delete=models.PROTECT)
    owner_id = models.UUIDField()
