import datetime
from django.core.management.base import BaseCommand
from django.utils import timezone
from events.models import User, Event, EventRegistration, Notification


class Command(BaseCommand):
    help = 'Seeds database with realistic events, students, registrations, and notifications matching reference screenshots'

    def handle(self, *args, **options):
        self.stdout.write("Starting database seeding...")

        # 1. Create Admin User
        admin_user, _ = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@hitam.org',
                'first_name': 'System',
                'last_name': 'Admin',
                'role': 'admin',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        admin_user.set_password('adminpassword123')
        admin_user.save()
        self.stdout.write(f"Admin user ready: admin / adminpassword123")

        # 2. Create Primary Student (Bonagiri Ravali - 23e51a6622@hitam.org)
        primary_student, _ = User.objects.get_or_create(
            username='23e51a6622',
            defaults={
                'email': '23e51a6622@hitam.org',
                'first_name': 'Bonagiri',
                'last_name': 'Ravali',
                'roll_no': '23E51A6622',
                'branch': 'CSM',
                'year': '3rd Year',
                'college': 'HITAM',
                'role': 'student',
                'interests': ['AI_ML', 'HACKATHON', 'COMPETITION', 'TECH_FEST'],
            }
        )
        primary_student.set_password('studentpassword123')
        primary_student.interests = ['AI_ML', 'HACKATHON', 'COMPETITION', 'TECH_FEST']
        primary_student.save()

        # Create secondary students from registrations table
        students_data = [
            {'username': '24e55a6605', 'name': 'Raghavi', 'roll': '24E55A6605', 'branch': 'CSM', 'college': 'Hitam'},
            {'username': '23e51a6653', 'name': 'gayatri', 'roll': '23E51A6653', 'branch': 'CSM', 'college': 'Hitam'},
            {'username': 'bob', 'name': 'Bob', 'roll': '23E51A6699', 'branch': 'CSE', 'college': 'HITAM'},
            {'username': 'carol', 'name': 'Carol', 'roll': '23E51A6688', 'branch': 'IT', 'college': 'HITAM'},
            {'username': 'alice', 'name': 'Alice', 'roll': '23E51A6677', 'branch': 'CSM', 'college': 'HITAM'},
        ]

        created_students = {'23e51a6622': primary_student}
        for s in students_data:
            stu, _ = User.objects.get_or_create(
                username=s['username'],
                defaults={
                    'email': f"{s['username']}@hitam.org",
                    'first_name': s['name'],
                    'roll_no': s['roll'],
                    'branch': s['branch'],
                    'year': '2nd Year',
                    'college': s['college'],
                    'role': 'student',
                    'interests': ['AI_ML', 'WORKSHOP', 'TECH_FEST'],
                }
            )
            stu.set_password('studentpassword123')
            stu.save()
            created_students[s['username']] = stu

        # 3. Create Events matching exact screenshots
        now = timezone.now()

        events_data = [
            {
                'title': 'HackVerse 2025 (Hackathon)',
                'category': 'HACKATHON',
                'date': now + datetime.timedelta(days=20, hours=4),
                'venue': 'HITAM Innovation Lab & Hackerspace',
                'description': 'A 36-hour inter-college hackathon where students collaborate to build innovative tech solutions to real-world campus and industrial challenges.',
                'tags': '#hackathon, #wwcode, #Free Entry',
                'seats_available': 100,
                'stay_required': True,
                'stay_duration': '3 days, overnight',
                'pros': 'Gain real-world coding and teamwork experience. Networking with industry mentors. Certificate & cash prizes for winners.',
                'cons': 'Requires staying overnight in the college for 3 days. Intense schedule with limited rest time.',
            },
            {
                'title': 'Code Clash',
                'category': 'COMPETITION',
                'date': now + datetime.timedelta(days=18, hours=2),
                'venue': 'Central Computing Facility, Lab 4',
                'description': 'A thrilling coding competition where participants solve real-world problems using Python, Java, or C++. Compete for top leaderboard spots.',
                'tags': '#Free Entry, #Coding, #Algorithms',
                'seats_available': 100,
                'stay_required': False,
                'stay_duration': '',
                'pros': 'Sharpen competitive programming speed, cash rewards, recognized placement perk.',
                'cons': 'Fast-paced algorithmic rounds with strict time limits.',
            },
            {
                'title': 'Frame It: Photography Contest',
                'category': 'COMPETITION',
                'date': now + datetime.timedelta(days=14, hours=6),
                'venue': 'Campus Amphitheatre & Quad',
                'description': 'Capture moments that matter — showcase your photography skills on the theme "Life on Campus." Open to all digital photography styles.',
                'tags': '#Free Entry, #Photography, #Art',
                'seats_available': 100,
                'stay_required': False,
                'pros': 'Display photographs at campus art gallery, certificate of artistic merit.',
                'cons': 'Participants must bring their own camera or high-res smartphone.',
            },
            {
                'title': 'Canvas Chronicles',
                'category': 'COMPETITION',
                'date': now + datetime.timedelta(days=11, hours=3),
                'venue': 'HITAM Design and Creative Arts Studio',
                'description': 'An exhibition of creative artworks, digital paintings, and sketches made by students. Express your artistic ideas freely.',
                'tags': '#Art, #Design, #Exhibition',
                'seats_available': 80,
                'stay_required': False,
                'pros': 'Get portfolio reviews from invited design faculty, win artistic recognition.',
                'cons': 'Medium preparation required in advance.',
            },
            {
                'title': 'Euphoria 2025: Cultural Night',
                'category': 'CULTURAL',
                'date': now + datetime.timedelta(days=8, hours=5),
                'venue': 'HITAM Open Air Amphitheatre',
                'description': 'The most anticipated musical and cultural fiesta with live acoustic performances, dance troupes, and fashion shows.',
                'tags': '#FestivalOfColors, #Cultural, #Music',
                'seats_available': 150,
                'stay_required': False,
                'pros': 'Electrifying atmosphere, celebrity guest DJs, refreshments provided.',
                'cons': 'High noise levels and crowded amphitheater.',
            },
            {
                'title': 'Machine Learning Basics',
                'category': 'AI_ML',
                'date': now + datetime.timedelta(days=6, hours=1),
                'venue': 'Seminar Hall Block B',
                'description': 'Hands-on practical session covering feature engineering, model training, evaluation, and deploying Scikit-Learn models.',
                'tags': '#AI_ML, #MachineLearning, #Free Entry',
                'seats_available': 120,
                'stay_required': False,
                'pros': 'Hands-on Jupyter notebooks, industry certification, beginner friendly.',
                'cons': 'Must bring personal laptop with Python pre-installed.',
            },
            {
                'title': 'Cultural Night: Music & Dance',
                'category': 'CULTURAL',
                'date': now + datetime.timedelta(days=4, hours=2),
                'venue': 'Main College Auditorium',
                'description': 'Ensemble fusion music, classical and western dance choreography presented by the university cultural club.',
                'tags': '#Dance, #Music, #Celebration',
                'seats_available': 100,
                'stay_required': False,
                'pros': 'Celebrates cultural heritage and talents across all college branches.',
                'cons': 'Limited seats available in main hall.',
            },
            {
                'title': 'cloud computing',
                'category': 'WORKSHOP',
                'date': now + datetime.timedelta(days=3, hours=4),
                'venue': 'Cloud Computing Lab 202',
                'description': 'Comprehensive hands-on workshop demonstrating containerization, AWS Lambda, Google Cloud Run, and CI/CD pipelines.',
                'tags': '#Cloud, #DevOps, #Workshop',
                'seats_available': 100,
                'stay_required': False,
                'pros': 'Cloud credits voucher for attendees, deploy live apps.',
                'cons': 'Prior knowledge of command-line tools is recommended.',
            },
            {
                'title': 'Annual Sports Meet 2024',
                'category': 'SPORTS',
                'date': now + datetime.timedelta(days=2, hours=3),
                'venue': 'HITAM Sports Complex & Athletic Track',
                'description': 'Inter-departmental track, field, football, basketball, and badminton tournaments.',
                'tags': '#Sports, #Athletics, #Fitness',
                'seats_available': 200,
                'stay_required': False,
                'pros': 'Trophies, medals, university sports team qualification.',
                'cons': 'Rigorous physical exertion.',
            },
            {
                'title': 'Rangotsav',
                'category': 'CULTURAL',
                'date': now + datetime.timedelta(days=1, hours=2),
                'venue': 'College Central Courtyard',
                'description': 'Festive burst of colors, floral rangoli competitions, cultural folk songs, and food carnival.',
                'tags': '#Rangotsav, #Colors, #Culture',
                'seats_available': 100,
                'stay_required': False,
                'pros': 'High vibrancy, photo booth, delicious campus treats.',
                'cons': 'May get color powder on clothes.',
            },
            {
                'title': 'Elysian',
                'category': 'CULTURAL',
                'date': now + datetime.timedelta(hours=18),
                'venue': 'Campus Lawn & Stage 1',
                'description': 'Flagship annual festival bringing together arts, robotics, street theater, and musical spectacles.',
                'tags': '#Elysian, #CollegeFest',
                'seats_available': 250,
                'stay_required': False,
                'pros': 'Mega campus extravaganza, high energy, networking.',
                'cons': 'Long hours of activities.',
            },
            {
                'title': 'Web Development Bootcamp',
                'category': 'WORKSHOP',
                'date': now + datetime.timedelta(hours=12),
                'venue': 'Software Lab 3',
                'description': 'Build and ship full-stack web applications with modern APIs, responsive layouts, and database backends.',
                'tags': '#WebDev, #JavaScript, #HandsOn',
                'seats_available': 100,
                'stay_required': False,
                'pros': 'Build a portfolio project by end of day.',
                'cons': 'Fast-paced coding pace.',
            },
            {
                'title': 'AI Workshop: Introduction to Machine Learning',
                'category': 'AI_ML',
                'date': now + datetime.timedelta(hours=8),
                'venue': 'CS Seminar Hall',
                'description': 'Foundational concepts of predictive modeling, data preprocessing, training classifiers, and neural networks.',
                'tags': '#AI_ML, #Intro, #Free Entry',
                'seats_available': 100,
                'stay_required': False,
                'pros': 'Perfect entry-point for beginners interested in AI.',
                'cons': 'Basic math and logic prerequisites.',
            },
            {
                'title': 'GDG',
                'category': 'TECH_FEST',
                'date': now + datetime.timedelta(hours=4),
                'venue': 'Tech Park Auditorium',
                'description': 'Google Developer Groups tech summit discussing web frameworks, Flutter, Google Cloud, and AI tools.',
                'tags': '#GDG, #Google, #DeveloperCommunity',
                'seats_available': 100,
                'stay_required': False,
                'pros': 'Swag, networking with Google Developer Experts.',
                'cons': 'Technical sessions require attention.',
            },
            {
                'title': 'TechFest 2024: Innovation Expo',
                'category': 'TECH_FEST',
                'date': now + datetime.timedelta(hours=2),
                'venue': 'HITAM Expo Convention Center',
                'description': 'Showcasing cutting-edge student projects, IoT hardware prototypes, autonomous drones, and innovative startups.',
                'tags': '#TechFest, #Hardware, #Robotics',
                'seats_available': 150,
                'stay_required': False,
                'pros': 'Angel investors and faculty judges present.',
                'cons': 'Crowded exhibition stalls.',
            },
            {
                'title': 'TEDXHITAM',
                'category': 'SEMINAR',
                'date': now + datetime.timedelta(hours=1),
                'venue': 'HITAM Convention Hall',
                'description': 'TEDx event showcasing curated ideas worth spreading from distinguished scholars, entrepreneurs, and thought leaders.',
                'tags': '#TEDx, #Inspiration, #Ideas',
                'seats_available': 120,
                'stay_required': False,
                'pros': 'World-class speakers, mind-expanding talks.',
                'cons': 'Strict silence and timing protocol inside hall.',
            },
        ]

        created_events = {}
        for ed in events_data:
            event, _ = Event.objects.get_or_create(
                title=ed['title'],
                defaults={
                    'category': ed['category'],
                    'date': ed['date'],
                    'venue': ed['venue'],
                    'description': ed['description'],
                    'tags': ed['tags'],
                    'seats_available': ed['seats_available'],
                    'stay_required': ed.get('stay_required', False),
                    'stay_duration': ed.get('stay_duration', ''),
                    'pros': ed.get('pros', ''),
                    'cons': ed.get('cons', ''),
                    'created_by': admin_user,
                }
            )
            created_events[event.title] = event

        self.stdout.write(f"Created {len(created_events)} events.")

        # 4. Create Registrations matching Screenshot 2/6
        registrations_records = [
            ('HackVerse 2025 (Hackathon)', '23e51a6622', 'Bonagiri Ravali', '23E51A6622', 'CSM', 'HITAM'),
            ('cloud computing', '24e55a6605', 'Raghavi', '24E55A6605', 'CSM', 'Hitam'),
            ('Elysian', '23e51a6653', 'gayatri', '23E51A6653', 'CSM', 'Hitam'),
            ('Rangotsav', '23e51a6622', 'Bonagiri Ravali', '23E51A6622', 'CSM', 'HITAM'),
            ('Elysian', '23e51a6622', 'Bonagiri Ravali', '23E51A6622', 'CSM', 'HITAM'),
            ('Code Clash', '23e51a6622', 'ravalibonagiri', '23E51A6622', 'CSM', 'HITAM'),
            ('Canvas Chronicles', '23e51a6622', 'ravalibonagiri', '23E51A6622', 'CSM', 'HITAM'),
            ('Frame It: Photography Contest', '23e51a6622', 'ravalibonagiri', '23E51A6622', 'CSM', 'HITAM'),
            ('Machine Learning Basics', '23e51a6622', 'ravalibonagiri', '23E51A6622', 'CSM', 'HITAM'),
            ('TEDXHITAM', 'carol', 'carol@student3', 'None', 'None', 'None'),
            ('GDG', 'carol', 'carol@student3', 'None', 'None', 'None'),
            ('Elysian', 'carol', 'carol@student3', 'None', 'None', 'None'),
            ('Canvas Chronicles', 'carol', 'carol@student3', 'None', 'None', 'None'),
            ('GDG', 'bob', 'bob@student2', 'None', 'None', 'None'),
            ('AI Workshop: Introduction to Machine Learning', 'bob', 'bob@student2', 'None', 'None', 'None'),
            ('Web Development Bootcamp', 'bob', 'bob@student2', 'None', 'None', 'None'),
            ('Elysian', 'bob', 'bob@student2', 'None', 'None', 'None'),
            ('Machine Learning Basics', 'bob', 'bob@student2', 'None', 'None', 'None'),
            ('Canvas Chronicles', 'bob', 'bob@student2', 'None', 'None', 'None'),
            ('Web Development Bootcamp', 'alice', 'alice@student1', 'None', 'None', 'None'),
            ('TechFest 2024: Innovation Expo', 'alice', 'alice@student1', 'None', 'None', 'None'),
            ('AI Workshop: Introduction to Machine Learning', 'alice', 'alice@student1', 'None', 'None', 'None'),
            ('Annual Sports Meet 2024', 'alice', 'alice@student1', 'None', 'None', 'None'),
        ]

        reg_count = 0
        for ev_title, username, s_name, roll, branch, college in registrations_records:
            if ev_title in created_events and username in created_students:
                ev = created_events[ev_title]
                st = created_students[username]
                reg, created = EventRegistration.objects.get_or_create(
                    event=ev,
                    student=st,
                    defaults={
                        'student_name': s_name,
                        'roll_no': roll,
                        'branch': branch,
                        'college': college,
                    }
                )
                if created:
                    reg_count += 1

        self.stdout.write(f"Created {reg_count} registrations.")

        # 5. Create Sample Notifications matching Screenshot 8/12
        if 'Euphoria 2025: Cultural Night' in created_events:
            Notification.objects.get_or_create(
                recipient=primary_student,
                title="Registration Confirmed",
                message="You have registered for Euphoria 2025: Cultural Night. Go attend!",
                defaults={'event': created_events['Euphoria 2025: Cultural Night'], 'is_read': False}
            )

        if 'HackVerse 2025 (Hackathon)' in created_events:
            Notification.objects.get_or_create(
                recipient=primary_student,
                title="New Event: HackVerse 2025 (Hackathon)",
                message="A new HACKATHON event 'HackVerse 2025 (Hackathon)' has been scheduled. Limited seats, register now!",
                defaults={'event': created_events['HackVerse 2025 (Hackathon)'], 'is_read': False}
            )

        self.stdout.write(self.style.SUCCESS("Database seeding successfully finished!"))
