from django.db import models
import uuid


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
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='approved')
    
    # Personal Details
    full_name = models.CharField(max_length=150)
    father_name = models.CharField(max_length=150, blank=True)
    mobile = models.CharField(max_length=15)
    blood_group = models.CharField(max_length=10, blank=True)
    photo = models.ImageField(upload_to='team_photos/')
    id_proof = models.ImageField(upload_to='id_proofs/', blank=True, null=True)  # Reporter ke liye Aadhar/ID

    # Location Details (Gaon / Tehsil Search ke liye)
    village = models.CharField(max_length=100)  # Gaon / Mohalla
    tehsil = models.CharField(max_length=100)   # Tehsil / Block (e.g., Bahoriband, Vijayraghavgarh)
    district = models.CharField(max_length=100, default='कटनी')
    state = models.CharField(max_length=100, default='मध्य प्रदेश')
    full_address = models.TextField()

    # ID Card Details
    designation = models.CharField(max_length=100, default='सक्रिय सदस्य')  # e.g., ब्लॉक रिपोर्टर - कटनी
    card_number = models.CharField(max_length=30, unique=True, blank=True)
    verify_token = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    joined_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Member ko turant ID card number mil jayega; Reporter ko Approve hone par milega
        if self.status == 'approved' and not self.card_number:
            prefix = 'MBA-RPT' if self.role == 'reporter' else 'MBA-MEM'
            count = TeamMember.objects.filter(role=self.role).count() + 101
            self.card_number = f"{prefix}-{count}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.full_name} ({self.role} - {self.status})"