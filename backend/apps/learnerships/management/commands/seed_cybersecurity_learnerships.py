"""
Management command to seed the 2026 Hosi Academy Cybersecurity Learnership Programmes.
6 specialised pathways, each 12 months duration.

Usage:
    python manage.py seed_cybersecurity_learnerships
    python manage.py seed_cybersecurity_learnerships --clear
"""
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from apps.learnerships.models import LearnershipProgramme


COMMON_FEATURES = (
    "CompTIA A+, Network+, Security+ foundation certifications. "
    "AI-integrated cybersecurity training (AI+ Security Level 1–3™). "
    "Hands-on labs (TryHackMe, HackTheBox). "
    "Capstone projects. Portfolio development. "
    "Job readiness training. Employer networking support."
)

COMMON_ENTRY = (
    "Zero prerequisites required. Entry-level friendly. "
    "Designed for beginners or career switchers."
)

COMMON_DURATION = 12

PROGRAMMES = [
    {
        "title": "SOC Analyst Learnership 2026",
        "role": "SOC Analyst",
        "specialization": "Cybersecurity",
        "focus": (
            "Threat monitoring, incident detection, and response. "
            "Security Operations Center (SOC) operations and tooling."
        ),
        "description": (
            "The SOC Analyst Learnership is a 12-month structured programme designed to prepare "
            "learners for careers in Security Operations. Learners will master security monitoring, "
            "SIEM tools, incident response, and threat detection through hands-on labs and "
            "real-world projects. " + COMMON_FEATURES
        ),
        "skills": ["Security monitoring", "SIEM tools", "Incident response", "Threat detection"],
        "certifications": ["CompTIA CySA+", "Microsoft SC-200", "GIAC GCIH"],
        "career_outcomes": "Security Operations Center (SOC) Analyst",
        "target_audience": "Beginners and career switchers interested in cybersecurity operations.",
    },
    {
        "title": "Security Engineer Learnership 2026",
        "role": "Security Engineer",
        "specialization": "Cybersecurity",
        "focus": (
            "Designing and securing networks and cloud infrastructure. "
            "Network security, cloud security, and infrastructure hardening."
        ),
        "description": (
            "The Security Engineer Learnership is a 12-month programme focused on network security, "
            "cloud security (AWS/Azure), firewall configuration, and infrastructure hardening. "
            "Learners develop hands-on skills through real-world lab environments. " + COMMON_FEATURES
        ),
        "skills": ["Network security", "Cloud security (AWS/Azure)", "Firewall configuration", "Infrastructure hardening"],
        "certifications": ["CompTIA CySA+", "Palo Alto PCCET", "CompTIA CASP+"],
        "career_outcomes": "Security Engineer, Cloud Security Engineer",
        "target_audience": "Aspiring security engineers with an interest in network and cloud security.",
    },
    {
        "title": "Security Consultant Learnership 2026",
        "role": "Security Consultant",
        "specialization": "Cybersecurity",
        "focus": (
            "Security risk assessment, compliance, and advisory. "
            "Risk management, security audits, and compliance frameworks."
        ),
        "description": (
            "The Security Consultant Learnership is a 12-month programme covering risk management, "
            "security audits, compliance frameworks, and security consulting. Learners develop the "
            "advisory and analytical skills needed to guide organisations on security strategy. " + COMMON_FEATURES
        ),
        "skills": ["Risk management", "Security audits", "Compliance frameworks", "Security consulting"],
        "certifications": ["CompTIA PenTest+", "AWS Security Certification", "CISSP"],
        "career_outcomes": "Security Consultant, Risk Analyst",
        "target_audience": "Learners interested in governance, risk, and compliance (GRC) in cybersecurity.",
    },
    {
        "title": "Red Teamer Learnership 2026",
        "role": "Penetration Tester",
        "specialization": "Cybersecurity",
        "focus": (
            "Offensive security and penetration testing. "
            "Ethical hacking, exploit development, and offensive security operations."
        ),
        "description": (
            "The Red Teamer Learnership is a 12-month offensive security programme covering "
            "ethical hacking, penetration testing, exploit development, and offensive security "
            "techniques. Learners work on real-world attack simulations and earn industry-leading "
            "offensive security certifications. " + COMMON_FEATURES
        ),
        "skills": ["Ethical hacking", "Penetration testing", "Exploit development", "Offensive security"],
        "certifications": ["OSCP", "AI+ Ethical Hacker", "OSWE", "OSED"],
        "career_outcomes": "Penetration Tester, Ethical Hacker, Red Team Operator",
        "target_audience": "Learners with a technical mindset interested in offensive security.",
    },
    {
        "title": "Blue Teamer Learnership 2026",
        "role": "Cyber Defense Analyst",
        "specialization": "Cybersecurity",
        "focus": (
            "Defensive cybersecurity and threat hunting. "
            "Threat hunting, defensive operations, log analysis, and incident detection."
        ),
        "description": (
            "The Blue Teamer Learnership is a 12-month defensive cybersecurity programme focused on "
            "threat hunting, defensive operations, log analysis, and incident detection. Learners "
            "develop the skills to detect, respond to, and neutralise cyber threats in real time. " + COMMON_FEATURES
        ),
        "skills": ["Threat hunting", "Defensive operations", "Log analysis", "Incident detection"],
        "certifications": ["Microsoft SC-200", "GIAC GCIH", "Tenable TCSE"],
        "career_outcomes": "Blue Team Analyst, Cyber Defense Analyst",
        "target_audience": "Learners interested in defending organisations against cyber attacks.",
    },
    {
        "title": "Bug Hunter Learnership 2026",
        "role": "Bug Bounty Hunter",
        "specialization": "Cybersecurity",
        "focus": (
            "Web application security and vulnerability research. "
            "Web hacking, vulnerability discovery, bug bounty skills, and application security."
        ),
        "description": (
            "The Bug Hunter Learnership is a 12-month web application security programme covering "
            "web hacking, vulnerability discovery, bug bounty skills, and application security. "
            "Learners develop the skills to identify and responsibly disclose vulnerabilities "
            "in web applications and earn globally recognised certifications. " + COMMON_FEATURES
        ),
        "skills": ["Web hacking", "Vulnerability discovery", "Bug bounty skills", "Application security"],
        "certifications": ["CompTIA PenTest+", "eWPT", "OSWE", "OSEP"],
        "career_outcomes": "Bug Bounty Hunter, Application Security Tester",
        "target_audience": "Learners with web development skills looking to move into security.",
    },
]

PHASE_STRUCTURE = [
    {"name": "Q1: Foundation", "order": 1, "duration_weeks": 13},
    {"name": "Q2: Specialisation", "order": 2, "duration_weeks": 13},
    {"name": "Q3: Application", "order": 3, "duration_weeks": 13},
    {"name": "Q4: Job Readiness", "order": 4, "duration_weeks": 13},
]


class Command(BaseCommand):
    help = "Seed the 2026 Hosi Academy Cybersecurity Learnership Programmes (6 pathways)"

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Delete existing cybersecurity learnerships before seeding",
        )

    def handle(self, *args, **options):
        if options["clear"]:
            deleted, _ = LearnershipProgramme.objects.filter(
                specialization="Cybersecurity"
            ).delete()
            self.stdout.write(self.style.WARNING(f"Deleted {deleted} existing cybersecurity learnerships."))

        created_count = 0
        updated_count = 0

        for prog in PROGRAMMES:
            slug = slugify(prog["title"])

            obj, created = LearnershipProgramme.objects.update_or_create(
                slug=slug,
                defaults=dict(
                    title=prog["title"],
                    role=prog["role"],
                    specialization=prog["specialization"],
                    focus=prog["focus"],
                    description=prog["description"],
                    entry_requirements=COMMON_ENTRY,
                    career_outcomes=prog["career_outcomes"],
                    target_audience=prog["target_audience"],
                    duration_months=COMMON_DURATION,
                    duration_weeks=COMMON_DURATION * 4,
                    category="Cybersecurity",
                    status="open",
                    is_featured=True,
                    active=True,
                    provider="Hosi Academy",
                    delivery_mode="hybrid",
                    nqf_level=5,
                    skills=prog["skills"],
                    modules=prog["certifications"],
                    intake_frequency="annual",
                    country="South Africa",
                    currency="ZAR",
                    is_funded=True,
                ),
            )

            if created:
                created_count += 1
                self.stdout.write(f"  Created: {prog['title']}")
            else:
                updated_count += 1
                self.stdout.write(f"  Updated: {prog['title']}")

        self.stdout.write(
            self.style.SUCCESS(
                f"\n✓ Cybersecurity learnerships seeded: {created_count} created, "
                f"{updated_count} updated. Total: {len(PROGRAMMES)} programmes."
            )
        )
