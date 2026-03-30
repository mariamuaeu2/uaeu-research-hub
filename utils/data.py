from copy import deepcopy
from datetime import datetime


def now_str():
    return datetime.now().strftime('%b %d, %I:%M %p')


def fake_file(name, text, mime='text/plain'):
    return {
        'name': name,
        'bytes': text.encode('utf-8'),
        'type': mime,
    }


DEMO_USERS = {
    'admin1': {'username': 'admin1', 'name': 'Admin User', 'role': 'admin'},
    'faculty1': {'username': 'faculty1', 'name': 'Dr. Sara Al Mansoori', 'role': 'faculty'},
    'student1': {'username': 'student1', 'name': 'Mariam Al Kaabi', 'role': 'student'},
}


INITIAL_PROJECTS = [
    {
        'id': 'P001',
        'title': 'AI-Based Matching for Senior Graduation Projects',
        'program_type': 'SGP',
        'department': 'Computer Science',
        'research_centre': 'College of Information Technology',
        'funding_type': 'Volunteer',
        'paid': False,
        'faculty_owner': 'faculty1',
        'faculty_name': 'Dr. Sara Al Mansoori',
        'abstract': 'Build a smart platform that recommends research opportunities based on interests, skills, and academic background.',
        'skills': ['Python', 'NLP', 'Streamlit', 'UI/UX'],
        'qualifications': 'CIT student preferred, interest in AI, good communication skills.',
        'duration': '2 semesters',
        'timeline': 'Apr 2026 - Jan 2027',
        'capacity': 4,
        'status': 'Open',
        'deliverables': ['Prototype', 'Matching module demo', 'Final report'],
        'milestones': [
            {'name': 'Proposal approval', 'due': '2026-04-20', 'status': 'Completed'},
            {'name': 'UI prototype', 'due': '2026-05-15', 'status': 'In Progress'},
            {'name': 'Matching demo', 'due': '2026-06-10', 'status': 'Upcoming'},
        ],
    },
    {
        'id': 'P002',
        'title': 'SURE+ Sustainability Analytics Dashboard',
        'program_type': 'SURE+',
        'department': 'Information Systems',
        'research_centre': 'Sustainability Research Center',
        'funding_type': 'Paid',
        'paid': True,
        'faculty_owner': 'faculty1',
        'faculty_name': 'Dr. Sara Al Mansoori',
        'abstract': 'Analyze student-led sustainability projects and visualize participation, impact, and reporting trends.',
        'skills': ['Data Analytics', 'Visualization', 'SQL'],
        'qualifications': 'Strong analytical skills and interest in sustainability metrics.',
        'duration': '10 weeks',
        'timeline': 'May 2026 - Jul 2026',
        'capacity': 2,
        'status': 'Open',
        'deliverables': ['Dashboard', 'Clean dataset', 'Presentation'],
        'milestones': [
            {'name': 'Dataset preparation', 'due': '2026-05-10', 'status': 'Upcoming'},
            {'name': 'Visual dashboard', 'due': '2026-06-01', 'status': 'Upcoming'},
        ],
    },
    {
        'id': 'P003',
        'title': 'District 4.0 Smart Lab Collaboration',
        'program_type': 'District 4.0',
        'department': 'Computer Engineering',
        'research_centre': 'Industry Innovation Lab',
        'funding_type': 'Volunteer',
        'paid': False,
        'faculty_owner': 'faculty1',
        'faculty_name': 'Dr. Sara Al Mansoori',
        'abstract': 'Support an industry-aligned smart lab project focused on sensors, dashboards, and student-faculty collaboration.',
        'skills': ['IoT', 'Dashboards', 'Python'],
        'qualifications': 'Interest in interdisciplinary prototyping and lab systems.',
        'duration': '1 semester',
        'timeline': 'Apr 2026 - Aug 2026',
        'capacity': 3,
        'status': 'Open',
        'deliverables': ['Sensor integration notes', 'Demo dashboard'],
        'milestones': [
            {'name': 'Lab onboarding', 'due': '2026-04-18', 'status': 'Completed'},
            {'name': 'Prototype check-in', 'due': '2026-05-20', 'status': 'Upcoming'},
        ],
    },
    {
        'id': 'P004',
        'title': 'SDG Research Idea Incubator',
        'program_type': 'SDG',
        'department': 'Data Science',
        'research_centre': 'UAEU Research Office',
        'funding_type': 'Volunteer',
        'paid': False,
        'faculty_owner': 'faculty1',
        'faculty_name': 'Dr. Sara Al Mansoori',
        'abstract': 'Develop and evaluate student-submitted ideas aligned with SDG impact themes relevant to the UAE.',
        'skills': ['Research Writing', 'Data Analysis', 'Presentation'],
        'qualifications': 'Interest in social impact research and literature review work.',
        'duration': '12 weeks',
        'timeline': 'Apr 2026 - Jul 2026',
        'capacity': 5,
        'status': 'Open',
        'deliverables': ['Idea shortlist', 'Impact mapping report'],
        'milestones': [
            {'name': 'Idea screening', 'due': '2026-04-25', 'status': 'In Progress'},
            {'name': 'Faculty review round', 'due': '2026-05-30', 'status': 'Upcoming'},
        ],
    },
    {
        'id': 'P005',
        'title': 'Paid Research Assistant for Academic Knowledge Base',
        'program_type': 'RA',
        'department': 'Information Technology',
        'research_centre': 'Digital Transformation Lab',
        'funding_type': 'Paid',
        'paid': True,
        'faculty_owner': 'faculty1',
        'faculty_name': 'Dr. Sara Al Mansoori',
        'abstract': 'Assist in organizing academic research content, tagging documents, and supporting faculty data workflows.',
        'skills': ['Documentation', 'Excel', 'Python'],
        'qualifications': 'Detail-oriented student with documentation and organization skills.',
        'duration': '6 months',
        'timeline': 'Apr 2026 - Sep 2026',
        'capacity': 1,
        'status': 'Open',
        'deliverables': ['Tagged archive', 'Workflow notes'],
        'milestones': [
            {'name': 'Archive audit', 'due': '2026-04-28', 'status': 'Upcoming'},
            {'name': 'Monthly progress log', 'due': '2026-05-30', 'status': 'Upcoming'},
        ],
    },
]


INITIAL_PROFILES = {
    'student1': {
        'major': 'Computer Science',
        'academic_standing': 'Senior',
        'gpa': 3.72,
        'skills': ['Python', 'Machine Learning', 'Research Writing', 'UI/UX'],
        'research_interests': ['Artificial Intelligence', 'Recommender Systems', 'Education Technology'],
        'experience': 'Completed a course project on text similarity and volunteered in a student innovation challenge.',
        'cv': fake_file('Mariam_AlKaabi_CV.pdf', 'Mock CV for Mariam Al Kaabi. Skills: Python, ML, UI/UX, research writing.'),
        'transcript': fake_file('Mariam_Transcript.pdf', 'Mock transcript. GPA: 3.72. Major: Computer Science.'),
        'proposal': fake_file('Research_Interest_Note.pdf', 'Mock proposal note describing interest in AI-based matching systems.'),
        'idea_submissions': [
            {
                'title': 'Adaptive Matching for SGP Team Formation',
                'summary': 'A student-led idea to recommend balanced SGP teams based on complementary skills and interests.',
                'status': 'Under Review',
                'faculty_notes': 'Promising concept for team formation and supervisor assignment.'
            },
            {
                'title': 'Research Skills Readiness Score',
                'summary': 'A lightweight scoring view that estimates whether a student profile is ready for SGP, SURE+, or RA opportunities.',
                'status': 'Accepted by Faculty',
                'faculty_notes': 'Accepted for further discussion as a possible SURE+ extension idea.'
            }
        ],
    },
    'faculty1': {
        'research_interests': ['Artificial Intelligence', 'Educational Technology', 'Data Systems'],
        'expertise': ['NLP', 'Student Research Systems', 'Applied Machine Learning'],
        'ongoing_projects': ['AI-Based Matching for Senior Graduation Projects', 'SURE+ Sustainability Analytics Dashboard'],
        'past_projects': ['Student Success Predictor', 'CIT Research Repository'],
        'publications': ['Adaptive Matching Interfaces in Higher Education (2025)', 'Lightweight AI for Academic Systems (2024)'],
        'supervision_capacity': 'Available for new SGP students',
    },
}


INITIAL_APPLICATIONS = [
    {
        'application_id': 'APP001',
        'project_id': 'P001',
        'project_title': 'AI-Based Matching for Senior Graduation Projects',
        'student_username': 'student1',
        'student_name': 'Mariam Al Kaabi',
        'faculty_username': 'faculty1',
        'status': 'Shortlisted',
        'submitted_at': '2026-03-25 13:20',
        'documents': {
            'cv': deepcopy(INITIAL_PROFILES['student1']['cv']),
            'transcript': deepcopy(INITIAL_PROFILES['student1']['transcript']),
            'proposal': deepcopy(INITIAL_PROFILES['student1']['proposal']),
        },
    },
    {
        'application_id': 'APP002',
        'project_id': 'P002',
        'project_title': 'SURE+ Sustainability Analytics Dashboard',
        'student_username': 'student1',
        'student_name': 'Mariam Al Kaabi',
        'faculty_username': 'faculty1',
        'status': 'Under Review',
        'submitted_at': '2026-03-27 10:10',
        'documents': {
            'cv': deepcopy(INITIAL_PROFILES['student1']['cv']),
            'transcript': deepcopy(INITIAL_PROFILES['student1']['transcript']),
            'proposal': deepcopy(INITIAL_PROFILES['student1']['proposal']),
        },
    },
    {
        'application_id': 'APP003',
        'project_id': 'P005',
        'project_title': 'Paid Research Assistant for Academic Knowledge Base',
        'student_username': 'student1',
        'student_name': 'Mariam Al Kaabi',
        'faculty_username': 'faculty1',
        'status': 'Accepted',
        'submitted_at': '2026-03-21 09:40',
        'documents': {
            'cv': deepcopy(INITIAL_PROFILES['student1']['cv']),
            'transcript': deepcopy(INITIAL_PROFILES['student1']['transcript']),
            'proposal': deepcopy(INITIAL_PROFILES['student1']['proposal']),
        },
    },
]
INITIAL_ANNOUNCEMENTS = [
    {'title': 'UAEU Research Week Registration Open', 'body': 'Students can now register for research workshops and faculty-led briefings.', 'date': '2026-03-28'},
    {'title': 'SGP Proposal Deadline Reminder', 'body': 'Final proposal submissions are due on April 20, 2026.', 'date': '2026-03-27'},
]

INITIAL_IMPACT = {
    'publications': 8,
    'awards': 3,
    'participation_rate': 74,
    'completed_projects': 21,
}


INITIAL_CHATS = {
    'dm_student_faculty': {
        'type': 'direct',
        'name': 'Dr. Sara Al Mansoori',
        'participants': ['student1', 'faculty1'],
        'messages': [
            {'sender': 'faculty1', 'text': 'Welcome. Feel free to ask about the SGP opportunities that match your profile.', 'timestamp': now_str(), 'attachment': None},
            {'sender': 'student1', 'text': 'Thank you, doctor. I am especially interested in AI-based research projects.', 'timestamp': now_str(), 'attachment': None},
        ],
    },
    'group_sgp_team': {
        'type': 'group',
        'name': 'SGP Team - Matching Platform',
        'participants': ['student1', 'faculty1'],
        'messages': [
            {'sender': 'faculty1', 'text': 'Please keep milestone updates and shared files here for coordination.', 'timestamp': now_str(), 'attachment': None},
            {'sender': 'faculty1', 'text': 'I uploaded the initial scope notes to discuss in our next meeting.', 'timestamp': now_str(), 'attachment': fake_file('scope_notes.txt', 'Initial scope notes for the SGP matching platform demo.')},
        ],
    },
}


def clone_initial_state():
    return {
        'users': deepcopy(DEMO_USERS),
        'projects': deepcopy(INITIAL_PROJECTS),
        'profiles': deepcopy(INITIAL_PROFILES),
        'applications': deepcopy(INITIAL_APPLICATIONS),
        'announcements': deepcopy(INITIAL_ANNOUNCEMENTS),
        'impact': deepcopy(INITIAL_IMPACT),
        'chats': deepcopy(INITIAL_CHATS),
    }
