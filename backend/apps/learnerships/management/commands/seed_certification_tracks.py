# apps/learnerships/management/commands/seed_certification_tracks.py
from django.core.management.base import BaseCommand
from apps.learnerships.models import CertificationTrack, CertificationItem
from decimal import Decimal

class Command(BaseCommand):
    help = 'Seed all certification tracks (SOC Analyst, Security Engineer, Security Consultant, Red Teamer, Blue Teamer, Bug Hunter)'

    def handle(self, *args, **kwargs):
        self.stdout.write('🗑️  Deleting existing tracks...')
        CertificationTrack.objects.all().delete()
        CertificationItem.objects.all().delete()

        # SOC ANALYST - Total Cert Cost: $6,900
        self.stdout.write('Creating SOC Analyst track...')
        soc = CertificationTrack.objects.create(
            name='SOC Analyst',
            track_type='soc_analyst',
            description='Security Operations Center Analyst certification track',
            total_cert_cost=Decimal('6900.00'),
            platform_cost=Decimal('240.00'),
            instructor_cost=Decimal('600.00'),
            total_cost=Decimal('7740.00'),
            sales_price=Decimal('11610.00'),
            monthly_price=Decimal('967.50'),
            gross_margin=Decimal('3870.00'),
        )

        # Phase 1 - Foundation
        for cert in [
            ('CompTIA A+', 'Core hardware & OS', 'phase_1_foundation', 246),
            ('CompTIA Network+', 'Networking fundamentals', 'phase_1_foundation', 358),
            ('CompTIA Security+', 'Security concepts', 'phase_1_foundation', 392),
            ('AI+ Security Level 1™', 'Intro AI in cybersecurity', 'phase_1_foundation', 400),
            ('TryHackMe Premium (1 yr)', 'Lab platform', 'phase_1_foundation', 99),
            ('Study Materials – Phase 1', 'Digital resources', 'phase_1_foundation', 200),
        ]:
            CertificationItem.objects.create(
                track=soc, name=cert[0], description=cert[1],
                phase=cert[2], cert_cost=Decimal(str(cert[3]))
            )

        # Phase 2 - Vendor Spec
        for cert in [
            ('CompTIA CySA+', 'Threat & vulnerability analysis', 'phase_2_vendor_spec', 392),
            ('AI+ Security Level 2™', 'Intermediate AI security', 'phase_2_vendor_spec', 500),
            ('Microsoft SC-200', 'MS Sentinel / Defender', 'phase_2_vendor_spec', 165),
            ('CrowdStrike CCFR', 'Falcon platform', 'phase_2_vendor_spec', 250),
            ('Study Materials – Phase 2', 'Digital resources', 'phase_2_vendor_spec', 300),
        ]:
            CertificationItem.objects.create(
                track=soc, name=cert[0], description=cert[1],
                phase=cert[2], cert_cost=Decimal(str(cert[3]))
            )

        # Phase 3 - Practical/Readiness
        for cert in [
            ('AI+ Security Level 3™', 'Expert AI security', 'phase_3_practical', 600),
            ('TryHackMe SOC Level 2', 'Advanced SOC labs', 'phase_3_practical', 99),
            ('GIAC GCIH', 'Incident handler cert', 'phase_3_practical', 2499),
            ('Study Materials – Phase 3', 'Digital resources', 'phase_3_practical', 400),
        ]:
            CertificationItem.objects.create(
                track=soc, name=cert[0], description=cert[1],
                phase=cert[2], cert_cost=Decimal(str(cert[3]))
            )

        # SECURITY ENGINEER - Total Cert Cost: $5,871
        self.stdout.write('Creating Security Engineer track...')
        se = CertificationTrack.objects.create(
            name='Security Engineer',
            track_type='security_engineer',
            description='Cybersecurity Engineering certification track',
            total_cert_cost=Decimal('5871.00'),
            platform_cost=Decimal('240.00'),
            instructor_cost=Decimal('600.00'),
            total_cost=Decimal('6711.00'),
            sales_price=Decimal('10066.50'),
            monthly_price=Decimal('838.88'),
            gross_margin=Decimal('3355.50'),
        )

        # Phase 1 - Foundation
        for cert in [
            ('CompTIA A+', 'Core hardware & OS', 'phase_1_foundation', 246),
            ('CompTIA Network+', 'Networking fundamentals', 'phase_1_foundation', 358),
            ('CompTIA Security+', 'Security concepts', 'phase_1_foundation', 392),
            ('AI+ Security Level 1™', 'Intro AI in cybersecurity', 'phase_1_foundation', 400),
            ('AI+ Network™', 'AI-powered network security', 'phase_1_foundation', 500),
            ('TryHackMe Premium (1 yr)', 'Lab platform', 'phase_1_foundation', 99),
            ('Study Materials – Phase 1', 'Digital resources', 'phase_1_foundation', 200),
        ]:
            CertificationItem.objects.create(
                track=se, name=cert[0], description=cert[1],
                phase=cert[2], cert_cost=Decimal(str(cert[3]))
            )

        # Phase 2 - Vendor Spec
        for cert in [
            ('CompTIA CySA+', 'Threat & vulnerability analysis', 'phase_2_vendor_spec', 392),
            ('AI+ Security Level 2™', 'Intermediate AI security', 'phase_2_vendor_spec', 500),
            ('Microsoft AZ-500', 'Azure Security Engineer', 'phase_2_vendor_spec', 165),
            ('Palo Alto PCCET', 'Cybersecurity entry-level', 'phase_2_vendor_spec', 150),
            ('Study Materials – Phase 2', 'Digital resources', 'phase_2_vendor_spec', 300),
        ]:
            CertificationItem.objects.create(
                track=se, name=cert[0], description=cert[1],
                phase=cert[2], cert_cost=Decimal(str(cert[3]))
            )

        # Phase 3 - Practical/Readiness
        for cert in [
            ('CompTIA CASP+', 'Advanced security practitioner', 'phase_3_practical', 494),
            ('AI+ Security Level 3™', 'Expert AI security', 'phase_3_practical', 600),
            ('Fortinet NSE 4', 'Network security professional', 'phase_3_practical', 400),
            ('Zscaler ZCCA-IA', 'Zero Trust cloud security', 'phase_3_practical', 275),
            ('Study Materials – Phase 3', 'Digital resources', 'phase_3_practical', 400),
        ]:
            CertificationItem.objects.create(
                track=se, name=cert[0], description=cert[1],
                phase=cert[2], cert_cost=Decimal(str(cert[3]))
            )

        # SECURITY CONSULTANT - Total Cert Cost: $7,087
        self.stdout.write('Creating Security Consultant track...')
        sc = CertificationTrack.objects.create(
            name='Security Consultant',
            track_type='security_consultant',
            description='Cybersecurity Consulting certification track',
            total_cert_cost=Decimal('7087.00'),
            platform_cost=Decimal('240.00'),
            instructor_cost=Decimal('600.00'),
            total_cost=Decimal('7927.00'),
            sales_price=Decimal('11890.50'),
            monthly_price=Decimal('990.88'),
            gross_margin=Decimal('3963.50'),
        )

        # Phase 1 - Foundation
        for cert in [
            ('CompTIA A+', 'Core hardware & OS', 'phase_1_foundation', 246),
            ('CompTIA Network+', 'Networking fundamentals', 'phase_1_foundation', 358),
            ('CompTIA Security+', 'Security concepts', 'phase_1_foundation', 392),
            ('AI+ Security Level 1™', 'Intro AI in cybersecurity', 'phase_1_foundation', 400),
            ('AI+ Security Compliance™', 'AI compliance & governance', 'phase_1_foundation', 500),
            ('TryHackMe Premium (1 yr)', 'Lab platform', 'phase_1_foundation', 99),
            ('Study Materials – Phase 1', 'Digital resources', 'phase_1_foundation', 200),
        ]:
            CertificationItem.objects.create(
                track=sc, name=cert[0], description=cert[1],
                phase=cert[2], cert_cost=Decimal(str(cert[3]))
            )

        # Phase 2 - Vendor Spec
        for cert in [
            ('CompTIA CySA+', 'Threat & vulnerability analysis', 'phase_2_vendor_spec', 392),
            ('CompTIA PenTest+', 'Penetration testing', 'phase_2_vendor_spec', 392),
            ('AI+ Security Level 2™', 'Intermediate AI security', 'phase_2_vendor_spec', 500),
            ('AWS Security Specialty', 'AWS cloud security', 'phase_2_vendor_spec', 300),
            ('Microsoft SC-100', 'MS Cybersecurity Architect', 'phase_2_vendor_spec', 165),
            ('Study Materials – Phase 2', 'Digital resources', 'phase_2_vendor_spec', 400),
        ]:
            CertificationItem.objects.create(
                track=sc, name=cert[0], description=cert[1],
                phase=cert[2], cert_cost=Decimal(str(cert[3]))
            )

        # Phase 3 - Practical/Readiness
        for cert in [
            ('CompTIA CASP+', 'Advanced security practitioner', 'phase_3_practical', 494),
            ('AI+ Security Level 3™', 'Expert AI security', 'phase_3_practical', 600),
            ('Executive Intro to RSAIF', 'Risk & security framework', 'phase_3_practical', 400),
            ('CISSP', 'Gold standard security cert', 'phase_3_practical', 749),
            ('Study Materials – Phase 3', 'Digital resources', 'phase_3_practical', 500),
        ]:
            CertificationItem.objects.create(
                track=sc, name=cert[0], description=cert[1],
                phase=cert[2], cert_cost=Decimal(str(cert[3]))
            )

        # RED TEAMER - Total Cert Cost: $9,577
        self.stdout.write('Creating Red Teamer track...')
        rt = CertificationTrack.objects.create(
            name='Red Teamer',
            track_type='red_teamer',
            description='Offensive Security / Red Teaming certification track',
            total_cert_cost=Decimal('9577.00'),
            platform_cost=Decimal('240.00'),
            instructor_cost=Decimal('600.00'),
            total_cost=Decimal('10417.00'),
            sales_price=Decimal('15625.50'),
            monthly_price=Decimal('1302.12'),
            gross_margin=Decimal('5208.50'),
        )

        # Phase 1 - Foundation
        for cert in [
            ('CompTIA A+', 'Core hardware & OS', 'phase_1_foundation', 246),
            ('CompTIA Network+', 'Networking fundamentals', 'phase_1_foundation', 358),
            ('CompTIA Security+', 'Security concepts', 'phase_1_foundation', 392),
            ('AI+ Security Level 1™', 'Intro AI in cybersecurity', 'phase_1_foundation', 400),
            ('TryHackMe Premium (1 yr)', 'Lab platform', 'phase_1_foundation', 99),
            ('Study Materials – Phase 1', 'Digital resources', 'phase_1_foundation', 200),
        ]:
            CertificationItem.objects.create(
                track=rt, name=cert[0], description=cert[1],
                phase=cert[2], cert_cost=Decimal(str(cert[3]))
            )

        # Phase 2 - Vendor Spec
        for cert in [
            ('CompTIA PenTest+', 'Penetration testing', 'phase_2_vendor_spec', 392),
            ('AI+ Ethical Hacker™', 'AI-powered ethical hacking', 'phase_2_vendor_spec', 600),
            ('OSCP', 'Offensive Security cert', 'phase_2_vendor_spec', 1599),
            ('Burp Suite Certified Practitioner', 'Web app security', 'phase_2_vendor_spec', 99),
            ('Study Materials – Phase 2', 'Digital resources', 'phase_2_vendor_spec', 400),
        ]:
            CertificationItem.objects.create(
                track=rt, name=cert[0], description=cert[1],
                phase=cert[2], cert_cost=Decimal(str(cert[3]))
            )

        # Phase 3 - Practical/Readiness
        for cert in [
            ('CompTIA CASP+', 'Advanced security practitioner', 'phase_3_practical', 494),
            ('AI+ Security Level 3™', 'Expert AI security', 'phase_3_practical', 600),
            ('OSWE', 'Web expert cert', 'phase_3_practical', 1599),
            ('OSED', 'Exploit dev cert', 'phase_3_practical', 1599),
            ('Study Materials – Phase 3', 'Digital resources', 'phase_3_practical', 500),
        ]:
            CertificationItem.objects.create(
                track=rt, name=cert[0], description=cert[1],
                phase=cert[2], cert_cost=Decimal(str(cert[3]))
            )

        # BLUE TEAMER - Total Cert Cost: $8,095
        self.stdout.write('Creating Blue Teamer track...')
        bt = CertificationTrack.objects.create(
            name='Blue Teamer',
            track_type='blue_teamer',
            description='Cybersecurity Defense / Blue Teaming certification track',
            total_cert_cost=Decimal('8095.00'),
            platform_cost=Decimal('240.00'),
            instructor_cost=Decimal('600.00'),
            total_cost=Decimal('8935.00'),
            sales_price=Decimal('13402.50'),
            monthly_price=Decimal('1116.88'),
            gross_margin=Decimal('4467.50'),
        )

        # Phase 1 - Foundation
        for cert in [
            ('CompTIA A+', 'Core hardware & OS', 'phase_1_foundation', 246),
            ('CompTIA Network+', 'Networking fundamentals', 'phase_1_foundation', 358),
            ('CompTIA Security+', 'Security concepts', 'phase_1_foundation', 392),
            ('AI+ Security Level 1™', 'Intro AI in cybersecurity', 'phase_1_foundation', 400),
            ('TryHackMe Premium (1 yr)', 'Lab platform', 'phase_1_foundation', 99),
            ('Study Materials – Phase 1', 'Digital resources', 'phase_1_foundation', 200),
        ]:
            CertificationItem.objects.create(
                track=bt, name=cert[0], description=cert[1],
                phase=cert[2], cert_cost=Decimal(str(cert[3]))
            )

        # Phase 2 - Vendor Spec
        for cert in [
            ('CompTIA CySA+', 'Threat & vulnerability analysis', 'phase_2_vendor_spec', 392),
            ('AI+ Security Level 2™', 'Intermediate AI security', 'phase_2_vendor_spec', 500),
            ('AI+ Network™', 'AI-powered network security', 'phase_2_vendor_spec', 500),
            ('Microsoft SC-200', 'MS Sentinel / Defender', 'phase_2_vendor_spec', 165),
            ('CrowdStrike CCFR', 'Falcon platform', 'phase_2_vendor_spec', 250),
            ('Study Materials – Phase 2', 'Digital resources', 'phase_2_vendor_spec', 300),
        ]:
            CertificationItem.objects.create(
                track=bt, name=cert[0], description=cert[1],
                phase=cert[2], cert_cost=Decimal(str(cert[3]))
            )

        # Phase 3 - Practical/Readiness
        for cert in [
            ('CompTIA CASP+', 'Advanced security practitioner', 'phase_3_practical', 494),
            ('AI+ Security Level 3™', 'Expert AI security', 'phase_3_practical', 600),
            ('GIAC GCIH', 'Incident handler cert', 'phase_3_practical', 2499),
            ('Tenable TCSE', 'Vulnerability management', 'phase_3_practical', 300),
            ('Study Materials – Phase 3', 'Digital resources', 'phase_3_practical', 400),
        ]:
            CertificationItem.objects.create(
                track=bt, name=cert[0], description=cert[1],
                phase=cert[2], cert_cost=Decimal(str(cert[3]))
            )

        # BUG HUNTER - Total Cert Cost: $7,983
        self.stdout.write('Creating Bug Hunter track...')
        bh = CertificationTrack.objects.create(
            name='Bug Hunter',
            track_type='bug_hunter',
            description='Bug Bounty / Web Application Security certification track',
            total_cert_cost=Decimal('7983.00'),
            platform_cost=Decimal('240.00'),
            instructor_cost=Decimal('600.00'),
            total_cost=Decimal('8823.00'),
            sales_price=Decimal('13234.50'),
            monthly_price=Decimal('1102.88'),
            gross_margin=Decimal('4411.50'),
        )

        # Phase 1 - Foundation
        for cert in [
            ('CompTIA A+', 'Core hardware & OS', 'phase_1_foundation', 246),
            ('CompTIA Network+', 'Networking fundamentals', 'phase_1_foundation', 358),
            ('CompTIA Security+', 'Security concepts', 'phase_1_foundation', 392),
            ('AI+ Security Level 1™', 'Intro AI in cybersecurity', 'phase_1_foundation', 400),
            ('TryHackMe Premium (1 yr)', 'Lab platform', 'phase_1_foundation', 99),
            ('Study Materials – Phase 1', 'Digital resources', 'phase_1_foundation', 200),
        ]:
            CertificationItem.objects.create(
                track=bh, name=cert[0], description=cert[1],
                phase=cert[2], cert_cost=Decimal(str(cert[3]))
            )

        # Phase 2 - Vendor Spec
        for cert in [
            ('CompTIA PenTest+', 'Penetration testing', 'phase_2_vendor_spec', 392),
            ('AI+ Ethical Hacker™', 'AI-powered ethical hacking', 'phase_2_vendor_spec', 600),
            ('Burp Suite Certified Practitioner', 'Web app security', 'phase_2_vendor_spec', 99),
            ('eLearnSecurity eWPT', 'Web pen testing', 'phase_2_vendor_spec', 499),
            ('Study Materials – Phase 2', 'Digital resources', 'phase_2_vendor_spec', 400),
        ]:
            CertificationItem.objects.create(
                track=bh, name=cert[0], description=cert[1],
                phase=cert[2], cert_cost=Decimal(str(cert[3]))
            )

        # Phase 3 - Practical/Readiness
        for cert in [
            ('AI+ Security Level 3™', 'Expert AI security', 'phase_3_practical', 600),
            ('OSWE', 'Web expert cert', 'phase_3_practical', 1599),
            ('OSEP', 'Evasion techniques cert', 'phase_3_practical', 1599),
            ('Study Materials – Phase 3', 'Digital resources', 'phase_3_practical', 500),
        ]:
            CertificationItem.objects.create(
                track=bh, name=cert[0], description=cert[1],
                phase=cert[2], cert_cost=Decimal(str(cert[3]))
            )

        self.stdout.write(self.style.SUCCESS('✅ All 6 certification tracks seeded successfully!'))
        self.stdout.write('\nTrack Summary:')
        self.stdout.write('=' * 60)
        for track in CertificationTrack.objects.all():
            self.stdout.write(f'  {track.name}:')
            self.stdout.write(f'    Total Cert Cost: ${track.total_cert_cost}')
            self.stdout.write(f'    Total Cost (incl. platform + instructor): ${track.total_cost}')
            self.stdout.write(f'    Sales Price (50% markup): ${track.sales_price}')
            self.stdout.write(f'    Monthly Price: ${track.monthly_price}')
            self.stdout.write(f'    Gross Margin: ${track.gross_margin}')
            self.stdout.write('')
