# apps/learnerships/management/commands/seed_certification_tracks.py
from django.core.management.base import BaseCommand
from apps.learnerships.models import CertificationTrack, CertificationItem
from decimal import Decimal

class Command(BaseCommand):
    help = 'Seed Blue Teamer and Bug Hunter certification tracks'

    def handle(self, *args, **kwargs):
        # BLUE TEAMER
        bt = CertificationTrack.objects.create(
            name='Blue Teamer',
            track_type='blue_teamer',
            description='Cybersecurity defense track',
            total_cert_cost=Decimal('8095.00'),
            platform_cost=Decimal('240.00'),
            instructor_cost=Decimal('600.00'),
            total_cost=Decimal('8935.00'),
            sales_price=Decimal('13402.50'),
            monthly_price=Decimal('1116.88'),
            gross_margin=Decimal('4467.50'),
        )
        
        # Phase 1
        for cert in [
            ('CompTIA A+', 'Core hardware & OS', 246),
            ('CompTIA Network+', 'Networking fundamentals', 358),
            ('CompTIA Security+', 'Security concepts', 392),
            ('AI+ Security Level 1™', 'Intro AI in cybersecurity', 400),
            ('TryHackMe Premium (1 yr)', 'Lab platform', 99),
            ('Study Materials – Phase 1', 'Digital resources', 200),
        ]:
            CertificationItem.objects.create(
                track=bt, name=cert[0], description=cert[1],
                phase='phase_1_foundation', cert_cost=Decimal(str(cert[2]))
            )
        
        # Phase 2
        for cert in [
            ('CompTIA CySA+', 'Threat & vulnerability analysis', 392),
            ('AI+ Security Level 2™', 'Intermediate AI security', 500),
            ('AI+ Network™', 'AI-powered network security', 500),
            ('Microsoft SC-200', 'MS Sentinel / Defender', 165),
            ('CrowdStrike CCFR', 'Falcon platform', 250),
            ('Study Materials – Phase 2', 'Digital resources', 300),
        ]:
            CertificationItem.objects.create(
                track=bt, name=cert[0], description=cert[1],
                phase='phase_2_vendor_spec', cert_cost=Decimal(str(cert[2]))
            )
        
        # Phase 3
        for cert in [
            ('CompTIA CASP+', 'Advanced security practitioner', 494),
            ('AI+ Security Level 3™', 'Expert AI security', 600),
            ('GIAC GCIH', 'Incident handler cert', 2499),
            ('Tenable TCSE', 'Vulnerability management', 300),
            ('Study Materials – Phase 3', 'Digital resources', 400),
        ]:
            CertificationItem.objects.create(
                track=bt, name=cert[0], description=cert[1],
                phase='phase_3_practical', cert_cost=Decimal(str(cert[2]))
            )
        
        # BUG HUNTER
        bh = CertificationTrack.objects.create(
            name='Bug Hunter',
            track_type='bug_hunter',
            description='Offensive security track',
            total_cert_cost=Decimal('7983.00'),
            platform_cost=Decimal('240.00'),
            instructor_cost=Decimal('600.00'),
            total_cost=Decimal('8823.00'),
            sales_price=Decimal('13234.50'),
            monthly_price=Decimal('1102.88'),
            gross_margin=Decimal('4411.50'),
        )
        
        # Phase 1
        for cert in [
            ('CompTIA A+', 'Core hardware & OS', 246),
            ('CompTIA Network+', 'Networking fundamentals', 358),
            ('CompTIA Security+', 'Security concepts', 392),
            ('AI+ Security Level 1™', 'Intro AI in cybersecurity', 400),
            ('TryHackMe Premium (1 yr)', 'Lab platform', 99),
            ('Study Materials – Phase 1', 'Digital resources', 200),
        ]:
            CertificationItem.objects.create(
                track=bh, name=cert[0], description=cert[1],
                phase='phase_1_foundation', cert_cost=Decimal(str(cert[2]))
            )
        
        # Phase 2
        for cert in [
            ('CompTIA PenTest+', 'Penetration testing', 392),
            ('AI+ Ethical Hacker™', 'AI-powered ethical hacking', 600),
            ('Burp Suite Certified Practitioner', 'Web app security', 99),
            ('eLearnSecurity eWPT', 'Web pen testing', 499),
            ('Study Materials – Phase 2', 'Digital resources', 400),
        ]:
            CertificationItem.objects.create(
                track=bh, name=cert[0], description=cert[1],
                phase='phase_2_vendor_spec', cert_cost=Decimal(str(cert[2]))
            )
        
        # Phase 3
        for cert in [
            ('AI+ Security Level 3™', 'Expert AI security', 600),
            ('OSWE', 'Web expert cert', 1599),
            ('OSEP', 'Evasion techniques cert', 1599),
            ('Study Materials – Phase 3', 'Digital resources', 500),
        ]:
            CertificationItem.objects.create(
                track=bh, name=cert[0], description=cert[1],
                phase='phase_3_practical', cert_cost=Decimal(str(cert[2]))
            )
        
        print('✅ Blue Teamer and Bug Hunter tracks seeded')
        print(f'Blue Teamer: ${bt.monthly_price}/month')
        print(f'Bug Hunter: ${bh.monthly_price}/month')
