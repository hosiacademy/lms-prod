from rest_framework import serializers
from .models import CertificationTrack, CertificationItem

class CertificationItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = CertificationItem
        fields = ['id', 'name', 'description', 'phase', 'cert_cost', 'order']

class CertificationTrackSerializer(serializers.ModelSerializer):
    certifications = CertificationItemSerializer(many=True, read_only=True)
    
    class Meta:
        model = CertificationTrack
        fields = ['id', 'name', 'track_type', 'description', 'total_cert_cost', 
                  'platform_cost', 'instructor_cost', 'total_cost', 'sales_price',
                  'monthly_price', 'gross_margin', 'certifications']
