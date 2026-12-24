from django.db import models
from django.utils import timezone
from datetime import timedelta
import uuid


class ReporterDesignation(models.Model):
    name_hi = models.CharField(max_length=120, verbose_name="पदनाम (हिंदी)")
    name_en = models.CharField(max_length=120, verbose_name="Designation (English)")
    order = models.PositiveIntegerField(default=0, help_text="क्रम संख्या")

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f"{self.name_hi} ({self.name_en})"

class TeamMember(models.Model):
    ROLE_CHOICES = [
        ('member', 'Sadasya (Member)'),
        ('reporter', 'Patrakar (Reporter)'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='member')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    # Personal Details
    full_name = models.CharField(max_length=150)
    father_name = models.CharField(max_length=150, blank=True)
    mobile = models.CharField(max_length=15)
    blood_group = models.CharField(max_length=10, blank=True)
    photo = models.ImageField(upload_to='team_photos/')
    id_proof = models.ImageField(upload_to='id_proofs/', blank=True, null=True)

    # ₹120 Annual Membership Payment Details
    payment_amount = models.PositiveIntegerField(default=120)
    payment_screenshot = models.ImageField(upload_to='payment_proofs/', blank=True, null=True)

    # Location Details (जिला एवं राज्यवार नेटवर्क के लिए)
    village = models.CharField(max_length=100)
    tehsil = models.CharField(max_length=100)
    district = models.CharField(max_length=100, default='कटनी')
    state = models.CharField(max_length=100, default='मध्य प्रदेश')
    full_address = models.TextField()
    work_area = models.CharField(max_length=150, blank=True, verbose_name="कार्यक्षेत्र")

    # ID Card & Official Letters Details
    designation = models.CharField(max_length=100, default='वार्षिक सदस्य')
    card_number = models.CharField(max_length=50, unique=True, null=True, blank=True)
    verify_token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    joined_at = models.DateTimeField(auto_now_add=True)
    approved_date = models.DateField(null=True, blank=True)
    valid_until = models.DateField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if self.status == 'approved':
            if not self.card_number:
                prefix = 'MBKAAINA-RPT' if self.role == 'reporter' else 'MBKAAINA-MEM'
                count = TeamMember.objects.filter(role=self.role).count() + 101
                self.card_number = f"{prefix}-{count}"
            if not self.approved_date:
                self.approved_date = timezone.localdate()
            if not self.valid_until:
                self.valid_until = self.approved_date + timedelta(days=365)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.full_name} ({self.role} - {self.status})"