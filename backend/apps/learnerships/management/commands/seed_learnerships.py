# apps/learnerships/management/commands/seed_learnerships.py
from django.core.management.base import BaseCommand
from apps.learnerships.models import LearnershipProgramme
from datetime import date, timedelta


class Command(BaseCommand):
    help = 'Seed the database with AI & Blockchain Learnership Programmes'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding Technical AI Learnership Programmes...')

        # Clear existing learnerships (optional - comment out if you want to keep existing data)
        # LearnershipProgramme.objects.all().delete()

        learnerships_data = [
            {
                'title': 'AI Developer / Machine Learning Engineer Learnership',
                'role': 'AI Developer / ML Engineer',
                'slug': 'ai-developer-ml-engineer',
                'specialization': 'AI Development & Machine Learning',
                'nqf_level': 'NQF 6',
                'duration_months': 9,
                'description': '''
Build AI applications and machine learning models from foundation to production.
This comprehensive 9-month part-time programme combines AICERTs certification with
vendor-specific training from AWS, Azure, and Google Cloud. Includes 3-5 practical
projects and a capstone deployment project.
                '''.strip(),
                'entry_requirements': '''
- High school mathematics (algebra, statistics)
- Computer science fundamentals
- Programming basics (Python preferred)
- Problem-solving and analytical skills
                '''.strip(),
                'career_outcomes': '''
AI Developer, ML Engineer, AI Application Developer. Average salary increase of 62%
from $77,311 (entry) to $125,439 (certified). High demand in tech companies, startups,
and enterprise organizations.
                '''.strip(),
                'target_audience': 'University graduates and professionals with basic programming knowledge',
                'category': 'AI & Blockchain',
                'status': 'open',
                'max_participants': 30,
                'current_participants': 0,
                'enrollment_deadline': date.today() + timedelta(days=60),
                'start_date': date.today() + timedelta(days=90),
                'end_date': date.today() + timedelta(days=360),
                'provider': 'Hosi Academy',
                'accreditation_body': 'AICERTs',
                'certificate': 'AI+ Developer™ (AT-310) + Vendor Certifications',
                'delivery_mode': 'hybrid',
                'location': 'Montecasino Boulevard, Fourways',
                'country': 'South Africa',
                'city': 'Johannesburg',
                'stipend_amount': 2500.00,
                'currency': 'ZAR',
                'is_funded': True,
                'is_featured': True,
                'active': True,
                'skills': ['Python', 'TensorFlow', 'Machine Learning', 'Deep Learning', 'Computer Vision', 'NLP'],
                'modules': [
                    'Level 1: AICERTs AI+ Developer™ Foundation (40 hours)',
                    'Level 2: AWS/Azure/GCP ML Certifications',
                    'Level 3: ML Pipeline, Computer Vision App, NLP Chatbot Projects',
                    'Level 4: End-to-end AI Application Capstone'
                ],
            },
            {
                'title': 'AI Engineer / Deep Learning Specialist Learnership',
                'role': 'AI Engineer / DL Specialist',
                'slug': 'ai-engineer-deep-learning',
                'specialization': 'Deep Learning & Neural Networks',
                'nqf_level': 'NQF 7',
                'duration_months': 9,
                'description': '''
Master advanced AI architecture and deep learning models. Specializes in LLMs,
Generative AI, and neural networks. Includes NVIDIA Deep Learning Institute
certifications and hands-on transformer model projects.
                '''.strip(),
                'entry_requirements': '''
- AI+ Data™ or AI+ Developer™ prerequisite recommended
- Strong programming skills (Python)
- Understanding of machine learning fundamentals
- Mathematical foundation (linear algebra, calculus)
                '''.strip(),
                'career_outcomes': '''
AI Engineer, Deep Learning Specialist, LLM Engineer. Work on cutting-edge
AI systems, transformer models, and generative AI applications. High-growth career path.
                '''.strip(),
                'target_audience': 'Developers and engineers with ML foundation seeking DL specialization',
                'category': 'AI & Blockchain',
                'status': 'open',
                'max_participants': 25,
                'current_participants': 0,
                'enrollment_deadline': date.today() + timedelta(days=60),
                'start_date': date.today() + timedelta(days=90),
                'end_date': date.today() + timedelta(days=360),
                'provider': 'Hosi Academy',
                'accreditation_body': 'AICERTs, NVIDIA',
                'certificate': 'AI+ Engineer™ (AT-330) + DL Certifications',
                'delivery_mode': 'hybrid',
                'location': 'Montecasino Boulevard, Fourways',
                'country': 'South Africa',
                'city': 'Johannesburg',
                'stipend_amount': 2800.00,
                'currency': 'ZAR',
                'is_funded': True,
                'is_featured': True,
                'active': True,
                'skills': ['Neural Networks', 'TensorFlow', 'PyTorch', 'Transformers', 'LLMs', 'Generative AI'],
                'modules': [
                    'Level 1: AICERTs AI+ Engineer™ Foundation (40 hours)',
                    'Level 2: NVIDIA DL Institute + TensorFlow/PyTorch Certifications',
                    'Level 3: Transformer Models & Generative AI Projects',
                    'Level 4: LLM-based Application Capstone'
                ],
            },
            {
                'title': 'Cloud AI Engineer / MLOps Specialist Learnership',
                'role': 'Cloud AI Engineer / MLOps',
                'slug': 'cloud-ai-mlops',
                'specialization': 'Cloud AI & MLOps',
                'nqf_level': 'NQF 6',
                'duration_months': 9,
                'description': '''
Deploy AI systems at scale with cloud platforms and MLOps best practices. Master AWS,
Azure, and GCP ML services, Docker, Kubernetes, and CI/CD pipelines for AI applications.
                '''.strip(),
                'entry_requirements': '''
- Basic cloud computing knowledge
- Programming proficiency (Python)
- Understanding of ML fundamentals
- Familiarity with DevOps concepts (advantage)
                '''.strip(),
                'career_outcomes': '''
Cloud AI Engineer, MLOps Specialist, ML Platform Engineer. Build and maintain scalable
ML systems, automate deployment pipelines, ensure AI reliability in production environments.
                '''.strip(),
                'target_audience': 'Engineers interested in production AI systems and cloud platforms',
                'category': 'AI & Blockchain',
                'status': 'open',
                'max_participants': 30,
                'current_participants': 0,
                'enrollment_deadline': date.today() + timedelta(days=60),
                'start_date': date.today() + timedelta(days=90),
                'end_date': date.today() + timedelta(days=360),
                'provider': 'Hosi Academy',
                'accreditation_body': 'AICERTs, AWS, Azure, GCP',
                'certificate': 'AI+ Cloud™ (AT-110) + Cloud Certifications',
                'delivery_mode': 'hybrid',
                'location': 'Montecasino Boulevard, Fourways',
                'country': 'South Africa',
                'city': 'Johannesburg',
                'stipend_amount': 2600.00,
                'currency': 'ZAR',
                'is_funded': True,
                'is_featured': True,
                'active': False,  # Not yet offered
                'skills': ['AWS', 'Azure', 'GCP', 'Docker', 'Kubernetes', 'MLOps', 'CI/CD'],
                'modules': [
                    'Level 1: AICERTs AI+ Cloud™ Foundation (40 hours)',
                    'Level 2: AWS/Azure/GCP + DevOps Certifications',
                    'Level 3: ML Pipelines & Containerized AI Apps',
                    'Level 4: Scalable MLOps Platform Capstone'
                ],
            },
            {
                'title': 'Data Scientist / AI Data Engineer Learnership',
                'role': 'Data Scientist / AI Data Engineer',
                'slug': 'data-scientist-ai-data-engineer',
                'specialization': 'Data Science & Analytics',
                'nqf_level': 'NQF 6',
                'duration_months': 9,
                'description': '''
Master data handling, analytics, and engineering for AI systems. Learn statistical modeling,
data pipelines, Python/R programming, and turn data into actionable insights.
                '''.strip(),
                'entry_requirements': '''
- Strong mathematics and statistics background
- Programming basics (Python or R)
- Understanding of databases and SQL
- Analytical and problem-solving skills
                '''.strip(),
                'career_outcomes': '''
Data Scientist, AI Data Engineer, Analytics Engineer. Build data pipelines, develop
predictive models, extract insights from complex datasets for business decisions.
                '''.strip(),
                'target_audience': 'Analysts, statisticians, and developers interested in data-driven AI',
                'category': 'AI & Blockchain',
                'status': 'open',
                'max_participants': 30,
                'current_participants': 0,
                'enrollment_deadline': date.today() + timedelta(days=60),
                'start_date': date.today() + timedelta(days=90),
                'end_date': date.today() + timedelta(days=360),
                'provider': 'Hosi Academy',
                'accreditation_body': 'AICERTs, IBM, Microsoft',
                'certificate': 'AI+ Data™ (AT-120) + Data Analytics Certifications',
                'delivery_mode': 'hybrid',
                'location': 'Montecasino Boulevard, Fourways',
                'country': 'South Africa',
                'city': 'Johannesburg',
                'stipend_amount': 2400.00,
                'currency': 'ZAR',
                'is_funded': True,
                'is_featured': False,
                'active': True,
                'skills': ['Python', 'R', 'SQL', 'Statistical Modeling', 'Data Engineering', 'ML', 'Power BI'],
                'modules': [
                    'Level 1: AICERTs AI+ Data™ Foundation (40 hours)',
                    'Level 2: AWS/Azure Data Analytics + ML Certifications',
                    'Level 3: Data Pipelines & ML Model Projects',
                    'Level 4: Advanced Analytics System Capstone'
                ],
            },
            {
                'title': 'AI Security Engineer / Ethical Hacker Learnership',
                'role': 'AI Security Engineer',
                'slug': 'ai-security-ethical-hacker',
                'specialization': 'AI Cybersecurity',
                'nqf_level': 'NQF 7',
                'duration_months': 9,
                'description': '''
Combine AI with cybersecurity expertise. Learn AI-powered security tools, penetration testing,
adversarial machine learning, and defense against AI-based attacks.
                '''.strip(),
                'entry_requirements': '''
- Basic cybersecurity knowledge
- Programming skills (Python preferred)
- Understanding of networking and systems
- Ethical mindset and security awareness
                '''.strip(),
                'career_outcomes': '''
AI Security Engineer, Ethical Hacker, ML Security Specialist. Protect AI systems from attacks,
conduct penetration testing, build secure AI applications. High-demand field.
                '''.strip(),
                'target_audience': 'Security professionals and developers interested in AI security',
                'category': 'AI & Blockchain',
                'status': 'open',
                'max_participants': 20,
                'current_participants': 0,
                'enrollment_deadline': date.today() + timedelta(days=60),
                'start_date': date.today() + timedelta(days=90),
                'end_date': date.today() + timedelta(days=360),
                'provider': 'Hosi Academy',
                'accreditation_body': 'AICERTs, CompTIA, EC-Council',
                'certificate': 'AI+ Ethical Hacker™ (AT-220) + Security Certifications',
                'delivery_mode': 'hybrid',
                'location': 'Montecasino Boulevard, Fourways',
                'country': 'South Africa',
                'city': 'Johannesburg',
                'stipend_amount': 3000.00,
                'currency': 'ZAR',
                'is_funded': True,
                'is_featured': True,
                'active': False,  # Not yet offered
                'skills': ['Penetration Testing', 'AI Security', 'Adversarial ML', 'Metasploit', 'Nessus', 'Python'],
                'modules': [
                    'Level 1: AICERTs AI+ Ethical Hacker™ Foundation (40 hours)',
                    'Level 2: CompTIA Security+, CEH, Cloud Security Certifications',
                    'Level 3: Vulnerability Scanner & Adversarial Detection Projects',
                    'Level 4: Enterprise Security Platform Capstone'
                ],
            },
            {
                'title': 'Robotics AI Engineer Learnership',
                'role': 'Robotics AI Engineer',
                'slug': 'robotics-ai-engineer',
                'specialization': 'AI Robotics',
                'nqf_level': 'NQF 7',
                'duration_months': 9,
                'description': '''
Integrate AI with robotics systems. Master ROS, reinforcement learning, autonomous navigation,
and build intelligent robotic systems using simulation and hardware platforms.
                '''.strip(),
                'entry_requirements': '''
- Programming skills (Python, C++)
- Basic understanding of robotics concepts
- Interest in autonomous systems
- Problem-solving and engineering mindset
                '''.strip(),
                'career_outcomes': '''
Robotics AI Engineer, Autonomous Systems Developer. Design and develop intelligent robots,
autonomous vehicles, and industrial automation systems. Emerging high-growth field.
                '''.strip(),
                'target_audience': 'Engineers and developers interested in robotics and autonomous systems',
                'category': 'AI & Blockchain',
                'status': 'open',
                'max_participants': 20,
                'current_participants': 0,
                'enrollment_deadline': date.today() + timedelta(days=60),
                'start_date': date.today() + timedelta(days=90),
                'end_date': date.today() + timedelta(days=360),
                'provider': 'Hosi Academy',
                'accreditation_body': 'AICERTs, NVIDIA',
                'certificate': 'AI+ Robotics™ (AT-420) + ROS/NVIDIA Certifications',
                'delivery_mode': 'hybrid',
                'location': 'Montecasino Boulevard, Fourways',
                'country': 'South Africa',
                'city': 'Johannesburg',
                'stipend_amount': 2700.00,
                'currency': 'ZAR',
                'is_funded': True,
                'is_featured': False,
                'active': False,  # Not yet offered
                'skills': ['ROS', 'Reinforcement Learning', 'Gazebo', 'TurtleBot', 'Python', 'C++', 'Autonomous Systems'],
                'modules': [
                    'Level 1: AICERTs AI+ Robotics™ Foundation (40 hours)',
                    'Level 2: ROS Developer + NVIDIA Jetson Certifications',
                    'Level 3: Autonomous Navigation & RL Control Projects',
                    'Level 4: Intelligent Robotic System Capstone'
                ],
            },
            {
                'title': 'Computer Vision Engineer Learnership',
                'role': 'Computer Vision Engineer',
                'slug': 'computer-vision-engineer',
                'specialization': 'Computer Vision',
                'nqf_level': 'NQF 6',
                'duration_months': 9,
                'description': '''
Specialize in visual AI systems. Master image processing, object detection, segmentation,
and build advanced computer vision applications using OpenCV, CNN architectures, and modern frameworks.
                '''.strip(),
                'entry_requirements': '''
- Programming proficiency (Python)
- Basic machine learning knowledge
- Understanding of image processing concepts
- Mathematical foundation (linear algebra)
                '''.strip(),
                'career_outcomes': '''
Computer Vision Engineer, Visual AI Specialist. Develop facial recognition, object detection,
autonomous vehicle vision systems, medical imaging AI, and industrial inspection systems.
                '''.strip(),
                'target_audience': 'Developers interested in visual AI and image processing applications',
                'category': 'AI & Blockchain',
                'status': 'open',
                'max_participants': 25,
                'current_participants': 0,
                'enrollment_deadline': date.today() + timedelta(days=60),
                'start_date': date.today() + timedelta(days=90),
                'end_date': date.today() + timedelta(days=360),
                'provider': 'Hosi Academy',
                'accreditation_body': 'AICERTs, NVIDIA, OpenCV',
                'certificate': 'AI+ Developer™ (AT-310 - CV Focus) + CV Certifications',
                'delivery_mode': 'hybrid',
                'location': 'Montecasino Boulevard, Fourways',
                'country': 'South Africa',
                'city': 'Johannesburg',
                'stipend_amount': 2500.00,
                'currency': 'ZAR',
                'is_funded': True,
                'is_featured': False,
                'active': True,
                'skills': ['OpenCV', 'CNNs', 'Object Detection', 'Image Segmentation', 'YOLO', 'Detectron2', 'NVIDIA Jetson'],
                'modules': [
                    'Level 1: AICERTs AI+ Developer™ CV Modules (40 hours)',
                    'Level 2: NVIDIA DL for CV + OpenCV Certifications',
                    'Level 3: Object Detection & Segmentation Projects',
                    'Level 4: Advanced CV Application Capstone'
                ],
            },
            {
                'title': 'Natural Language Processing Engineer Learnership',
                'role': 'NLP Engineer',
                'slug': 'nlp-engineer',
                'specialization': 'Natural Language Processing',
                'nqf_level': 'NQF 7',
                'duration_months': 9,
                'description': '''
Master language AI and text processing. Learn transformer architectures, LLMs, text classification,
sentiment analysis, and build chatbots, QA systems, and NLP applications.
                '''.strip(),
                'entry_requirements': '''
- Strong programming skills (Python)
- Understanding of ML/DL fundamentals
- Interest in linguistics and language technology
- Analytical and problem-solving abilities
                '''.strip(),
                'career_outcomes': '''
NLP Engineer, Conversational AI Engineer, LLM Developer. Build chatbots, virtual assistants,
translation systems, content generation tools, and text analytics platforms.
                '''.strip(),
                'target_audience': 'Developers and linguists interested in language AI and chatbot development',
                'category': 'AI & Blockchain',
                'status': 'open',
                'max_participants': 25,
                'current_participants': 0,
                'enrollment_deadline': date.today() + timedelta(days=60),
                'start_date': date.today() + timedelta(days=90),
                'end_date': date.today() + timedelta(days=360),
                'provider': 'Hosi Academy',
                'accreditation_body': 'AICERTs, DeepLearning.AI',
                'certificate': 'AI+ Developer™ + AI+ Engineer™ (NLP Focus) + Specializations',
                'delivery_mode': 'hybrid',
                'location': 'Montecasino Boulevard, Fourways',
                'country': 'South Africa',
                'city': 'Johannesburg',
                'stipend_amount': 2600.00,
                'currency': 'ZAR',
                'is_funded': True,
                'is_featured': True,
                'active': False,  # Not yet offered
                'skills': ['Transformers', 'BERT', 'GPT', 'spaCy', 'NLTK', 'LangChain', 'Hugging Face', 'LLMs'],
                'modules': [
                    'Level 1: AICERTs AI+ Developer™ + Engineer™ NLP Modules (80 hours)',
                    'Level 2: DeepLearning.AI NLP + NVIDIA NLP Certifications',
                    'Level 3: Text Classification, NER, QA System Projects',
                    'Level 4: LLM Application Capstone'
                ],
            },
            {
                'title': 'Blockchain AI Developer Learnership',
                'role': 'Blockchain AI Developer',
                'slug': 'blockchain-ai-developer',
                'specialization': 'Blockchain & AI',
                'nqf_level': 'NQF 7',
                'duration_months': 9,
                'description': '''
Merge blockchain technology with AI. Learn smart contracts, DApps, decentralized AI systems,
and build blockchain-based AI applications for transparency and security.
                '''.strip(),
                'entry_requirements': '''
- Programming proficiency (JavaScript, Python, Solidity)
- Understanding of blockchain concepts
- Basic AI/ML knowledge (advantage)
- Interest in decentralized systems
                '''.strip(),
                'career_outcomes': '''
Blockchain AI Developer, DApp Developer, Smart Contract Engineer. Build decentralized AI
marketplaces, blockchain analytics, AI-powered DeFi systems, and Web3 applications.
                '''.strip(),
                'target_audience': 'Developers interested in blockchain, Web3, and decentralized AI systems',
                'category': 'AI & Blockchain',
                'status': 'open',
                'max_participants': 20,
                'current_participants': 0,
                'enrollment_deadline': date.today() + timedelta(days=60),
                'start_date': date.today() + timedelta(days=90),
                'end_date': date.today() + timedelta(days=360),
                'provider': 'Hosi Academy',
                'accreditation_body': 'AICERTs, Blockchain Council',
                'certificate': 'Bitcoin+ Developer™ (BC-200) + AI+ Developer™ + Blockchain Certs',
                'delivery_mode': 'hybrid',
                'location': 'Montecasino Boulevard, Fourways',
                'country': 'South Africa',
                'city': 'Johannesburg',
                'stipend_amount': 2800.00,
                'currency': 'ZAR',
                'is_funded': True,
                'is_featured': False,
                'active': True,
                'skills': ['Solidity', 'Smart Contracts', 'Web3.js', 'Ethereum', 'Hardhat', 'DApps', 'Python', 'AI'],
                'modules': [
                    'Level 1: AICERTs Bitcoin+ Developer™ + AI+ Developer™ (80 hours)',
                    'Level 2: Blockchain Council + Ethereum Developer Certifications',
                    'Level 3: Smart Contracts, DApps, AI Blockchain Analytics Projects',
                    'Level 4: Blockchain-AI Platform Capstone'
                ],
            },
            {
                'title': 'AI Quality Assurance / Testing Engineer Learnership',
                'role': 'AI QA / Testing Engineer',
                'slug': 'ai-qa-testing-engineer',
                'specialization': 'AI Quality Assurance',
                'nqf_level': 'NQF 6',
                'duration_months': 9,
                'description': '''
Ensure AI reliability and quality. Learn model testing, data validation, bias detection,
and build robust testing frameworks for AI systems to guarantee production-ready quality.
                '''.strip(),
                'entry_requirements': '''
- Programming skills (Python preferred)
- Understanding of software testing principles
- Basic AI/ML knowledge
- Attention to detail and analytical mindset
                '''.strip(),
                'career_outcomes': '''
AI QA Engineer, ML Testing Specialist, AI Validation Engineer. Test AI models, ensure
data quality, detect biases, monitor model performance in production environments.
                '''.strip(),
                'target_audience': 'QA professionals and developers interested in AI testing and quality assurance',
                'category': 'AI & Blockchain',
                'status': 'open',
                'max_participants': 25,
                'current_participants': 0,
                'enrollment_deadline': date.today() + timedelta(days=60),
                'start_date': date.today() + timedelta(days=90),
                'end_date': date.today() + timedelta(days=360),
                'provider': 'Hosi Academy',
                'accreditation_body': 'AICERTs, ISTQB',
                'certificate': 'AI+ Quality Assurance™ + ISTQB AI Testing Certifications',
                'delivery_mode': 'hybrid',
                'location': 'Montecasino Boulevard, Fourways',
                'country': 'South Africa',
                'city': 'Johannesburg',
                'stipend_amount': 2300.00,
                'currency': 'ZAR',
                'is_funded': True,
                'is_featured': False,
                'active': True,
                'skills': ['Testing Frameworks', 'Pytest', 'MLflow', 'Model Validation', 'Data Quality', 'Prometheus', 'Selenium'],
                'modules': [
                    'Level 1: AICERTs AI+ Quality Assurance™ Foundation (40 hours)',
                    'Level 2: ISTQB CTFL, CT-AI, Advanced AI Testing Certifications',
                    'Level 3: Testing Framework, Data Validation, Model Monitoring Projects',
                    'Level 4: Enterprise AI QA Platform Capstone'
                ],
            },
        ]

        created_count = 0
        updated_count = 0

        for data in learnerships_data:
            learnership, created = LearnershipProgramme.objects.update_or_create(
                slug=data['slug'],
                defaults=data
            )
            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f'✓ Created: {learnership.title}'))
            else:
                updated_count += 1
                self.stdout.write(self.style.WARNING(f'↻ Updated: {learnership.title}'))

        self.stdout.write(self.style.SUCCESS(
            f'\n✅ Seeding complete! Created: {created_count}, Updated: {updated_count}'
        ))
        self.stdout.write(f'Total learnerships in database: {LearnershipProgramme.objects.count()}')
