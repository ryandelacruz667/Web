"""Database initialization and models"""
import sqlite3
import os
from datetime import datetime
from config import DATABASE, UPLOAD_FOLDER

def get_db():
    """Get database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database with schema"""
    # Create uploads directory if it doesn't exist
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'admin',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create evidence_items table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS evidence_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id TEXT UNIQUE NOT NULL,
            parameter TEXT NOT NULL,
            section TEXT NOT NULL,
            description TEXT NOT NULL,
            file_path TEXT,
            original_filename TEXT,
            uploaded_by INTEGER,
            uploaded_at TIMESTAMP,
            file_size INTEGER,
            FOREIGN KEY (uploaded_by) REFERENCES users(id)
        )
    ''')
    
    conn.commit()
    
    # Create default admin user if it doesn't exist
    from config import DEFAULT_ADMIN_USERNAME, DEFAULT_ADMIN_PASSWORD
    from auth import hash_password  # Import here to avoid circular dependency
    cursor.execute('SELECT id FROM users WHERE username = ?', (DEFAULT_ADMIN_USERNAME,))
    if not cursor.fetchone():
        password_hash = hash_password(DEFAULT_ADMIN_PASSWORD)
        cursor.execute(
            'INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)',
            (DEFAULT_ADMIN_USERNAME, password_hash, 'admin')
        )
        conn.commit()
    
    # Initialize evidence items from the HTML structure
    init_evidence_items(cursor, conn)
    
    conn.close()

def init_evidence_items(cursor, conn):
    """Initialize all evidence items from Parameters A-E"""
    # Check if items already exist
    cursor.execute('SELECT COUNT(*) FROM evidence_items')
    if cursor.fetchone()[0] > 0:
        return  # Items already initialized
    
    # Define all evidence items
    evidence_items = [
        # PARAMETER A: STUDENT SERVICES PROGRAM (SSP)
        # SYSTEM - INPUTS AND PROCESSES
        ('a_s1', 'A', 'SYSTEM - INPUTS AND PROCESSES', 'S.1. The Institution has Student Services Program (SSP).'),
        ('a_s2', 'A', 'SYSTEM - INPUTS AND PROCESSES', 'S.2. The Student Affairs Services (SAS) program is consistent with the vision and mission of the Institution, goals of the College/Academic Unit and objectives of the Program.'),
        ('a_s3', 'A', 'SYSTEM - INPUTS AND PROCESSES', 'S.3. The objectives of the SAS are clearly defined.'),
        ('a_s4', 'A', 'SYSTEM - INPUTS AND PROCESSES', 'S.4. The objectives of the SAS are in accordance with CMO No. 9 series of 2013.'),
        ('a_s5', 'A', 'SYSTEM - INPUTS AND PROCESSES', 'S.5. The SAS is composed of: S.5.1. student welfare programs and services; and S.5.2. student development programs and services.'),
        ('a_s6', 'A', 'SYSTEM - INPUTS AND PROCESSES', 'S.6. The following basic services are available: S.6.1. Student Welfare; S.6.1.1. Information and Orientation Services; S.6.1.2. Guidance and Counseling Services; S.6.1.3. Career and Job Placement Services; S.6.1.4. Economic Enterprise Development; S.6.1.5. Student Handbook Development. S.6.2. Student Development; S.6.2.1. Student Activities; S.6.2.2. Student Organizations and Activities; S.6.2.3. Leadership Training; S.6.2.4. Student Council/Government; S.6.2.5. Student Discipline; S.6.2.6. Student Publication/Year Book. S.6.3. Institutional Student Programs and Services; S.6.3.1. Admission Services; S.6.3.2. Scholarships and Financial Assistance (SFA); S.6.3.3. Food Services; S.6.3.4. Health and Wellness Services; S.6.3.5. Safety and Security Services; S.6.3.6. Student Housing and Residential Services; S.6.3.7. Multi-Faith and Inter-faith Services; S.6.3.8. Foreign/International Students Services (whenever applicable); S.6.3.9. Services for Students with Special Needs; S.6.3.10. Culture and Arts Programs; S.6.3.11. Sports and Development Programs; S.6.3.12. Social and Community Involvement Programs; S.6.3.13. others (please specify).'),
        ('a_s7', 'A', 'SYSTEM - INPUTS AND PROCESSES', 'S.7. There is a SAS Unit that manages student affairs development and welfare programs.'),
        ('a_s8', 'A', 'SYSTEM - INPUTS AND PROCESSES', 'S.8. The SAS Unit has an organizational structure indicating its relationship with other Units.'),
        ('a_s9', 'A', 'SYSTEM - INPUTS AND PROCESSES', 'S.9. The SAS Unit is headed by a qualified official.'),
        ('a_s10', 'A', 'SYSTEM - INPUTS AND PROCESSES', 'S.10. The SAS Unit is staffed with qualified personnel.'),
        ('a_s11', 'A', 'SYSTEM - INPUTS AND PROCESSES', 'Administrative Support S.11. The various student services are provided with adequate staff, physical facilities, equipment and materials (e.g. one (1) guidance counselor for every 1,000 students, etc.)'),
        ('a_s12', 'A', 'SYSTEM - INPUTS AND PROCESSES', 'S.12. There is sufficient budget allocation for the Student Affairs and Services of the Institution.'),
        # IMPLEMENTATION
        ('a_i1', 'A', 'IMPLEMENTATION', 'I.1. The objectives of the SAS are disseminated and understood by the students, faculty, staff and administrators.'),
        ('a_i2', 'A', 'IMPLEMENTATION', 'I.2. The SAS plans, implements, monitors and coordinates programs and services for student welfare and development.'),
        ('a_i3', 'A', 'IMPLEMENTATION', 'I.3. Prompt, courteous and efficient services in the handling of business transactions with students are evident.'),
        ('a_i4', 'A', 'IMPLEMENTATION', 'I.4. The SAS staff receive salaries on time.'),
        ('a_i5', 'A', 'IMPLEMENTATION', 'I.5. The SAS is represented in the policy and decision-making body of the Institution.'),
        ('a_i6', 'A', 'IMPLEMENTATION', 'I.6. The projects and activities of the SAS Unit are recognized and implemented.'),
        ('a_i7', 'A', 'IMPLEMENTATION', 'I.7. There is a continuous and systematic evaluation of the effectiveness of the programs and services for student welfare and development.'),
        # OUTCOME/S
        ('a_o1', 'A', 'OUTCOME/S', 'O.1. The students are satisfied with the Student Services Program.'),
        
        # PARAMETER B: STUDENT WELFARE
        # SYSTEM - INPUTS AND PROCESSES
        ('b_s1', 'B', 'SYSTEM - INPUTS AND PROCESSES', 'S.1. The Institution has a Student Handbook containing comprehensive information on programs and services for student welfare and development.'),
        ('b_s2', 'B', 'SYSTEM - INPUTS AND PROCESSES', 'S.2. A regular and comprehensive Orientation Program is held for new, returning and continuing students.'),
        ('b_s3', 'B', 'SYSTEM - INPUTS AND PROCESSES', 'S.3. The information materials on educational, career, personal and social concerns are readily available, such as: S.3.1. R.A. 9262 or Anti Violence Against Women and Children Act; S.3.2. Anti-Bullying Act; S.3.3. Guidelines on drug abuse prevention and control; S.3.4. R.A. 7877 or the Anti-Sexual Harassment Act of 1995; S.3.5. HIV AIDS awareness; S.3.6. Self-care and healthy lifestyles; S.3.7. R.A. 9442, particularly on the provision on public ridicule and vilification against persons with disability.'),
        ('b_s4', 'B', 'SYSTEM - INPUTS AND PROCESSES', 'S.4. The Guidance and Counseling Program provides the following services: S.4.1. Information and Inventory; S.4.2. counseling; S.4.3. appraisal and testing; S.4.4. placement and follow-up; S.4.5. referral.'),
        ('b_s5', 'B', 'SYSTEM - INPUTS AND PROCESSES', 'S.5. Gender-sensitive individual and group counseling is provided.'),
        ('b_s6', 'B', 'SYSTEM - INPUTS AND PROCESSES', 'S.6. Counseling Services consider cultural differences.'),
        ('b_s7', 'B', 'SYSTEM - INPUTS AND PROCESSES', 'S.7. The Guidance Program is headed by a licensed Guidance Counselor with at least a master\'s degree in Guidance and Counseling.'),
        ('b_s8', 'B', 'SYSTEM - INPUTS AND PROCESSES', 'S.8. All the Guidance Counselors are licensed.'),
        ('b_s9', 'B', 'SYSTEM - INPUTS AND PROCESSES', 'S.9. The Guidance Program is supported by qualified staff.'),
        ('b_s10', 'B', 'SYSTEM - INPUTS AND PROCESSES', 'S.10. Every student has an updated profile at the guidance office.'),
        ('b_s11', 'B', 'SYSTEM - INPUTS AND PROCESSES', 'S.11. A counseling room is provided for students including those with special needs.'),
        ('b_s12', 'B', 'SYSTEM - INPUTS AND PROCESSES', 'S.12. There is a well-planned assessment program for students with appropriate standardized psychological tests.'),
        ('b_s13', 'B', 'SYSTEM - INPUTS AND PROCESSES', 'S.13. Career seminars and job placement services are available for the students.'),
        ('b_s14', 'B', 'SYSTEM - INPUTS AND PROCESSES', 'S.14. There is a mechanism to establish partnership and collaboration with other institutions, agencies and industry.'),
        ('b_s15', 'B', 'SYSTEM - INPUTS AND PROCESSES', 'S.15. There is mechanism for storing and archiving student records for reference purposes.'),
        # IMPLEMENTATION
        ('b_i1', 'B', 'IMPLEMENTATION', 'I.1. The ratio of Guidance Counselor to student population is 1:1000.'),
        ('b_i2', 'B', 'IMPLEMENTATION', 'I.2. Counseling and other student records are maintained and kept confidential.'),
        ('b_i3', 'B', 'IMPLEMENTATION', 'I.3. Appropriate intervention programs and services are adopted to promote and enhance student welfare and development.'),
        ('b_i4', 'B', 'IMPLEMENTATION', 'I.4. The Guidance Office maintains an updated inventory of student cumulative records.'),
        ('b_i5', 'B', 'IMPLEMENTATION', 'I.5. The psychological tests are administered, scored and interpreted by qualified staff and the results are kept confidential.'),
        ('b_i6', 'B', 'IMPLEMENTATION', 'I.6. The test results are disseminated to concerned parties.'),
        ('b_i7', 'B', 'IMPLEMENTATION', 'I.7. Test results are utilized in designing activities to meet student needs.'),
        ('b_i8', 'B', 'IMPLEMENTATION', 'I.8. A scheme for appropriate follow-up and referrals is utilized.'),
        ('b_i9', 'B', 'IMPLEMENTATION', 'I.9. The Guidance Office prepares valid appraisal data of students for career and job placement.'),
        ('b_i10', 'B', 'IMPLEMENTATION', 'I.10. Student placement is regularly monitored and followed up.'),
        ('b_i11', 'B', 'IMPLEMENTATION', 'I.11. The Institution maintains active networking with the schools, communities, alumni, and other concerned agencies for career and job placement of students.'),
        ('b_i12', 'B', 'IMPLEMENTATION', 'I.12. Career counseling is provided to enable students to choose appropriate major/field of specialization.'),
        ('b_i13', 'B', 'IMPLEMENTATION', 'I.13. Information materials on career and job opportunities are made accessible.'),
        ('b_i14', 'B', 'IMPLEMENTATION', 'I.14. The SAS maintains liaison with its alumni to follow up graduates job performance, vis-a-vis: I.14.1. awards received; I.14.2. key positions in private and/or government agencies; and I.14.3. status of the enterprise, if applicable.'),
        ('b_i15', 'B', 'IMPLEMENTATION', 'I.15. Skills development programs are conducted.'),
        ('b_i16', 'B', 'IMPLEMENTATION', 'I.16. The students are given assistance in career and job placement.'),
        ('b_i17', 'B', 'IMPLEMENTATION', 'I.17. The Institution encourages student economic ventures such as but not limited to: I.17.1. student laboratory cooperatives; I.17.2. entrepreneurial activities/projects; I.17.3. savings; and I.17.4. others (please specify)'),
        ('b_i18', 'B', 'IMPLEMENTATION', 'I.18. Updated information on student welfare and development are accessible and disseminated.'),
        ('b_i19', 'B', 'IMPLEMENTATION', 'I.19. The student body is involved in the development and revision of Student Handbook.'),
        # OUTCOME/S
        ('b_o1', 'B', 'OUTCOME/S', 'O.1. Quality student welfare services are available.'),
        
        # PARAMETER C: STUDENT DEVELOPMENT
        # SYSTEM - INPUTS AND PROCESSES
        ('c_s1', 'C', 'SYSTEM - INPUTS AND PROCESSES', 'S.1. The Institution has a system of accreditation, monitoring and evaluation of student organizations.'),
        ('c_s2', 'C', 'SYSTEM - INPUTS AND PROCESSES', 'S.2. The Institution provides adequate office space and other forms of support to accredited student organizations.'),
        ('c_s3', 'C', 'SYSTEM - INPUTS AND PROCESSES', 'S.3. There is coordination between the school administration and SAS concerning students with drug and other related problems.'),
        ('c_s4', 'C', 'SYSTEM - INPUTS AND PROCESSES', 'S.4. A mechanism to address student grievance is in place.'),
        ('c_s5', 'C', 'SYSTEM - INPUTS AND PROCESSES', 'S.5. Programs and opportunities to develop and enhance leadership among students are provided.'),
        # IMPLEMENTATION
        ('c_i1', 'C', 'IMPLEMENTATION', 'I.1. Requirements and procedures for recognition/accreditation of student organizations are widely disseminated.'),
        ('c_i2', 'C', 'IMPLEMENTATION', 'I.2. The Constitution and by-laws of student organizations incorporate participation and advocacy in social action activities.'),
        ('c_i3', 'C', 'IMPLEMENTATION', 'I.3. The institution conducts leadership training.'),
        ('c_i4', 'C', 'IMPLEMENTATION', 'I.4. The institution recognizes the right of the students to: I.4.1. govern themselves as a student body; I.4.2. be transparent and accountable to their constituents; and I.4.3. be represented in various fora where the students need to be consulted.'),
        ('c_i5', 'C', 'IMPLEMENTATION', 'I.5. The Institution ensures transparency in the development/revision of guidelines and procedures for the student council/government.'),
        ('c_i6', 'C', 'IMPLEMENTATION', 'I.6. The institution implements gender and disability sensitive rules and regulations published in a Student Handbook/Manual acceptable to students.'),
        ('c_i7', 'C', 'IMPLEMENTATION', 'I.7. Sanctions are enforced for misconduct such as but not limited to acts of vandalism, hazing, bullying, libelous statements and other negative acts that threaten peace and order inside and outside the school premises.'),
        ('c_i8', 'C', 'IMPLEMENTATION', 'I.8. Grievance Committee is established to ensure due process in dealing with students misconduct.'),
        ('c_i9', 'C', 'IMPLEMENTATION', 'I.9. The Institution supports the establishment and implementation of student publication as provided for in R.A. 7079, otherwise known as "Campus Journalism Act of 1991" and other media forms.'),
        ('c_i10', 'C', 'IMPLEMENTATION', 'I.10. The production/publication of a yearbook is encouraged.'),
        # OUTCOME/S
        ('c_o1', 'C', 'OUTCOME/S', 'O.1. Quality student development services are assured.'),
        
        # PARAMETER D: INSTITUTIONAL STUDENT PROGRAMS AND SERVICES
        # SYSTEM - INPUTS AND PROCESSES
        ('d_s1', 'D', 'SYSTEM - INPUTS AND PROCESSES', 'S.1. There is a system of student recruitment, selection, admission and retention.'),
        ('d_s2', 'D', 'SYSTEM - INPUTS AND PROCESSES', 'S.2. Admission requirements and procedures of persons with disabilities as stipulated in R.A. 7277 are in place.'),
        ('d_s3', 'D', 'SYSTEM - INPUTS AND PROCESSES', 'S.3. Scholarships and financial assistance in various forms are available to students.'),
        ('d_s4', 'D', 'SYSTEM - INPUTS AND PROCESSES', 'S.4. Policies and guidelines are institutionalized for students from marginalized sector of the country.'),
        ('d_s5', 'D', 'SYSTEM - INPUTS AND PROCESSES', 'S.5. There is a policy on wellness and healthy lifestyle.'),
        ('d_s6', 'D', 'SYSTEM - INPUTS AND PROCESSES', 'S.6. Buildings and facilities which conform with government standards are provided with accessible and safe amenities for persons with disabilities.'),
        ('d_s7', 'D', 'SYSTEM - INPUTS AND PROCESSES', 'S.7. There is a disaster risk reduction and management program in compliance with R.A. 10121, otherwise known as the "Philippine Disaster Risk Reduction and Management Act of 2010".'),
        ('d_s8', 'D', 'SYSTEM - INPUTS AND PROCESSES', 'S.8. Policies on the use of student facilities are in place.'),
        ('d_s9', 'D', 'SYSTEM - INPUTS AND PROCESSES', 'S.9. An integrated service program that caters to the various needs of foreign students are available, whenever applicable.'),
        ('d_s10', 'D', 'SYSTEM - INPUTS AND PROCESSES', 'S.10. A liaison officer is available to assist foreign students in their transactions with concerned government agencies, whenever applicable.'),
        ('d_s11', 'D', 'SYSTEM - INPUTS AND PROCESSES', 'S.11. There are programs for life skills training (e.g. conflict and stress management, harassment, etc.) counseling, testing and referrals for students with special needs.'),
        ('d_s12', 'D', 'SYSTEM - INPUTS AND PROCESSES', 'S.12. The institution provides opportunities for promotion and appreciation of culture and arts.'),
        ('d_s13', 'D', 'SYSTEM - INPUTS AND PROCESSES', 'S.13. The institution has well equipped offices for: S.13.1. Culture and the Arts; S.13.2. Sports Development; S.13.3. Student Publications; and S.13.4. Medical-Dental Clinic.'),
        ('d_s14', 'D', 'SYSTEM - INPUTS AND PROCESSES', 'S.14. There is a well-furnished medical-dental clinic.'),
        ('d_s15', 'D', 'SYSTEM - INPUTS AND PROCESSES', 'S.15. There is a medical and dental program designed for: S.15.1. diagnostic purposes; S.15.2. first aid; S.15.3. prevention and prophylaxis; and S.15.4. physical-dental exam.'),
        ('d_s16', 'D', 'SYSTEM - INPUTS AND PROCESSES', 'S.16. An updated information on student health condition is available to parents/guardians.'),
        ('d_s17', 'D', 'SYSTEM - INPUTS AND PROCESSES', 'S.17. There are mechanisms to promote national, sectoral and cultural sports activities and development in coordination with concerned agencies.'),
        ('d_s18', 'D', 'SYSTEM - INPUTS AND PROCESSES', 'S.18. There are financial assistance programs designed for: S.18.1. educational loans; S.18.2. student assistantship; S.18.3. attendance to seminars, training/sports, leadership, etc.; S.18.4. grants-in-aid; and S.18.5. others (please specify).'),
        # IMPLEMENTATION
        ('d_i1', 'D', 'IMPLEMENTATION', 'I.1. The faculty and students are properly informed of the admission and retention policies.'),
        ('d_i2', 'D', 'IMPLEMENTATION', 'I.2. The policies and procedures on selection, admission and retention of students are implemented.'),
        ('d_i3', 'D', 'IMPLEMENTATION', 'I.3. The following student admission records are filed and made available to concerned parties: I.3.1. enrollment trends; I.3.2. drop-out rate; I.3.3. licensure examination results and passing percentage; I.3.4. employability of graduates; I.3.5. student transferees; and I.3.6. student classification by specialization.'),
        ('d_i4', 'D', 'IMPLEMENTATION', 'I.4. Retention policies are approved by the Academic Council and confirmed by the Board of Regents/Trustees.'),
        ('d_i5', 'D', 'IMPLEMENTATION', 'I.5. The list of tuition and other school fees is posted conspicuously.'),
        ('d_i6', 'D', 'IMPLEMENTATION', 'I.6. The institution provides access to scholarship and financial assistance.'),
        ('d_i7', 'D', 'IMPLEMENTATION', 'I.7. Guidelines on scholarship and financial assistance are widely and promptly disseminated.'),
        ('d_i8', 'D', 'IMPLEMENTATION', 'I.8. Criteria for safety, sanitation and food choices in the school canteen/cafeteria are enforced.'),
        ('d_i9', 'D', 'IMPLEMENTATION', 'I.9. The institution coordinates with the local government for the safety and sanitation of food service outside the school premises.'),
        ('d_i10', 'D', 'IMPLEMENTATION', 'I.10. The institution periodically inspects food outlets for sanitation and hygiene. The sanitary permit is displayed in a prominent area of the food outlet.'),
        ('d_i11', 'D', 'IMPLEMENTATION', 'I.11. The primary health care services are administered to all students by licensed medical, dental and allied professionals.'),
        ('d_i12', 'D', 'IMPLEMENTATION', 'I.12. Facilities for keeping health care and updated health records of students are adequate and well-maintained.'),
        ('d_i13', 'D', 'IMPLEMENTATION', 'I.13. Policies and procedures in the selection of student athletes, performers, writers, etc. are implemented.'),
        ('d_i14', 'D', 'IMPLEMENTATION', 'I.14. Health and related laws, rules and regulations are enforced.'),
        ('d_i15', 'D', 'IMPLEMENTATION', 'I.15. Licensed and competent security personnel ensure the safety and security of students.'),
        ('d_i16', 'D', 'IMPLEMENTATION', 'I.16. Earthquake and fire drills involving students, faculty and administrative staff are conducted regularly.'),
        ('d_i17', 'D', 'IMPLEMENTATION', 'I.17. The institution establishes programs for the students to help in crime prevention, cleanliness and orderliness, observance of a clean and green environment, safety and security of the school premises.'),
        ('d_i18', 'D', 'IMPLEMENTATION', 'I.18. The institution provides assistance to students on accessible, affordable, clean, conducive to learning, dormitories and housing facilities.'),
        ('d_i19', 'D', 'IMPLEMENTATION', 'I.19. The institution ensures that the students right to practice his/her religion is respected.'),
        ('d_i20', 'D', 'IMPLEMENTATION', 'I.20. Submission of required reports on foreign students to concerned government agencies is done, whenever applicable.'),
        ('d_i21', 'D', 'IMPLEMENTATION', 'I.21. The Code of Conduct for foreign students in the country is enforced.'),
        ('d_i22', 'D', 'IMPLEMENTATION', 'I.22. The institution accommodates students with special needs.'),
        ('d_i23', 'D', 'IMPLEMENTATION', 'I.23. There is a regular submission of the list of students with special needs to the CHEDRO describing the Institutions intervention programs.'),
        ('d_i24', 'D', 'IMPLEMENTATION', 'I.24. Sports development programs are regularly conducted.'),
        ('d_i25', 'D', 'IMPLEMENTATION', 'I.25. The institution ensures opportunities for students to participate in socio and civic action activities.'),
        ('d_i26', 'D', 'IMPLEMENTATION', 'I.26. The students are covered with Life and Accident Insurance.'),
        ('d_i27', 'D', 'IMPLEMENTATION', 'I.27. The institution rewards SAS staff for exceptional job performance.'),
        ('d_i28', 'D', 'IMPLEMENTATION', 'I.28. The institution informs the students and other stakeholders on other related programs and services not cited in CMO No.9 s. 2013.'),
        # OUTCOME/S
        ('d_o1', 'D', 'OUTCOME/S', 'O.1. The institutional programs and services develop student potentials to the fullest.'),
        
        # PARAMETER E: RESEARCH, MONITORING AND EVALUATION
        # SYSTEM - INPUTS AND PROCESSES
        ('e_s1', 'E', 'SYSTEM - INPUTS AND PROCESSES', 'S.1. The institution has a research program on student affairs and services.'),
        ('e_s2', 'E', 'SYSTEM - INPUTS AND PROCESSES', 'S.2. There is mechanism for monitoring and evaluation of SAS programs.'),
        ('e_s3', 'E', 'SYSTEM - INPUTS AND PROCESSES', 'S.3. Monitoring and evaluation instruments are available.'),
        ('e_s4', 'E', 'SYSTEM - INPUTS AND PROCESSES', 'S.4. There is adequate funding for the conduct of SAS researches and monitoring and evaluation.'),
        # IMPLEMENTATION
        ('e_i1', 'E', 'IMPLEMENTATION', 'I.1. Researches on student affairs and services are conducted.'),
        ('e_i2', 'E', 'IMPLEMENTATION', 'I.2. Research results and outputs are disseminated and utilized.'),
        ('e_i3', 'E', 'IMPLEMENTATION', 'I.3. Regular monitoring and evaluation on the implementation of student services are conducted.'),
        ('e_i4', 'E', 'IMPLEMENTATION', 'I.4. Monitoring and evaluation instruments are developed, reviewed, and continuously improved.'),
        ('e_i5', 'E', 'IMPLEMENTATION', 'I.5. Reports are filed and submitted regularly to CHEDRO.'),
        # OUTCOME/S
        ('e_o1', 'E', 'OUTCOME/S', 'O.1. Research outputs are presented and published.'),
    ]
    
    # Insert all evidence items
    cursor.executemany(
        'INSERT INTO evidence_items (item_id, parameter, section, description) VALUES (?, ?, ?, ?)',
        evidence_items
    )
    
    conn.commit()

