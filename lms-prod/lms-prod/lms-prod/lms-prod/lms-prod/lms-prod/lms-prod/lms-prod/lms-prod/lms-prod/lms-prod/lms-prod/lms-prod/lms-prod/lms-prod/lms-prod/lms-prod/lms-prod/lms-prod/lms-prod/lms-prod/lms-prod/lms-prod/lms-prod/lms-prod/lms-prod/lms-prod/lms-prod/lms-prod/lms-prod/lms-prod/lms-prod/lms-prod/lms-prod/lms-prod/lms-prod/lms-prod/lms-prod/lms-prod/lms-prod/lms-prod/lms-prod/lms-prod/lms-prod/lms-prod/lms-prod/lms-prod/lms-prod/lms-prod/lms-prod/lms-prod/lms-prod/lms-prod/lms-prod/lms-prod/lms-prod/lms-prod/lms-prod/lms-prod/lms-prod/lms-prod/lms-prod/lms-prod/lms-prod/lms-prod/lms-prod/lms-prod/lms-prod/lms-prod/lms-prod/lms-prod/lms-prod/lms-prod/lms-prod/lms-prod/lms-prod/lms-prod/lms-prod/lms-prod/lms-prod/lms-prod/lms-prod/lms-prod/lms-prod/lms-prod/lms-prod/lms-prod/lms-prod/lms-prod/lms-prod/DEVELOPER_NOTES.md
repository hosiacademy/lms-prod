 # Developer & Operational Notes


 
---
## Source: backend\MIGRATION_COMMANDS.txt
---

# Backend Migration Commands
# Copy and paste these commands one by one in your PowerShell (venv) terminal

# ========================================
# STEP 1: Create Migrations
# ========================================
python manage.py makemigrations learner_portal

# ========================================
# STEP 2: Review What Will Be Migrated
# ========================================
python manage.py showmigrations learner_portal

# ========================================
# STEP 3: Apply Migrations
# ========================================
python manage.py migrate learner_portal

# ========================================
# STEP 4: Apply All Migrations
# ========================================
python manage.py migrate

# ========================================
# STEP 5: Verify Model Import
# ========================================
python manage.py shell -c "from apps.learner_portal.models import StudentProfile; print('StudentProfile loaded successfully')"

# ========================================
# STEP 6: Run Tests (Optional)
# ========================================
python manage.py test apps.learner_portal

# ========================================
# STEP 7: Start Server to Test
# ========================================
python manage.py runserver

# Then visit:
# - Admin: http://localhost:8000/admin/
# - API: http://localhost:8000/api/v1/student-portal/profile/me/
 
---
## Source: backend\READ_ME_FIRST.txt
---

========================================
  FIX INSTRUCTIONS - READ THIS FIRST
========================================

ISSUE FIXED:
âœ“ Database credentials updated (DB_USER=postgres)
âœ“ AICERTs credentials added (Partner ID: 262)
âœ“ Python cache cleared
âœ“ All files synced from Linux

NEXT STEP: Run this PowerShell command:

    .\FIX_AND_MIGRATE.ps1

This automated script will:
1. Clear all Python cache
2. Verify .env credentials
3. Test database connection
4. Create migrations for:
   - users (AICERTs fields)
   - aicerts_integration (new app)
   - reviews (new app)
5. Apply all migrations

========================================

ALTERNATIVE: Manual Steps
--------------------------

If the script doesn't work, run these commands manually:

1. Clear cache:
   Get-ChildItem -Recurse -Filter "__pycache__" -Directory | Remove-Item -Recurse -Force

2. Test database:
   python test_db_connection.py

3. Create migrations:
   python manage.py makemigrations users
   python manage.py makemigrations aicerts_integration
   python manage.py makemigrations reviews

4. Apply migrations:
   python manage.py migrate

5. Start server:
   python manage.py runserver

========================================

CREDENTIALS (from .env):
- DB_USER: postgres
- DB_PASSWORD: HosiAcad3my!P0stgr3s#2026$Secure
- DB_NAME: hosiacademylms
- AICERTS_PARTNER_ID: 262

========================================

TROUBLESHOOTING:

If you still get "lms_user" error:
1. Close ALL PowerShell/CMD windows
2. Open a NEW PowerShell window
3. Activate venv: .\venv\Scripts\activate
4. Run: .\FIX_AND_MIGRATE.ps1

If database connection fails:
1. Check PostgreSQL is running
2. Verify password in .env matches your PostgreSQL password
3. Test connection: psql -U postgres -d hosiacademylms

If "aicerts_integration not found":
1. Check folder exists: ls apps\aicerts_integration
2. Check it's in INSTALLED_APPS in settings.py

========================================

Once migrations complete successfully:
âœ“ Visit: http://localhost:8000/admin/
âœ“ Check: AICERTs Integration sections
âœ“ Test: API endpoints

Documentation: apps\aicerts_integration\README.md

========================================
 
---
## Source: backend\RUN_MIGRATIONS_NOW.txt
---

========================================================================
  PROVIDER-AGNOSTIC USER MODEL - MIGRATION INSTRUCTIONS
========================================================================

All migration files have been created! Follow these steps to apply them:

-------------------------------------------------------------------
STEP 1: Open PowerShell in Windows
-------------------------------------------------------------------
Press Win+X, select "PowerShell" or "Windows Terminal"

-------------------------------------------------------------------
STEP 2: Navigate to Backend Directory
-------------------------------------------------------------------
cd C:\Users\HosiTech\lms-monorepo\backend

-------------------------------------------------------------------
STEP 3: Run the PowerShell Script
-------------------------------------------------------------------
.\run_migrations.ps1

  OR run commands manually:

  python manage.py migrate

-------------------------------------------------------------------
WHAT WILL BE CREATED:
-------------------------------------------------------------------
âœ“ 5 new models in users app:
  - AuthenticationProvider
  - UserIdentity
  - CourseProviderEnrollment
  - CustomProfileField
  - UserCustomProfileValue

âœ“ 6 new fields in CourseProvider (learnerships app):
  - code
  - api_base_url
  - api_config
  - auth_provider
  - created_at
  - updated_at

âœ“ AICerts authentication provider seeded automatically

-------------------------------------------------------------------
AFTER MIGRATION:
-------------------------------------------------------------------
1. Restart Django server: python manage.py runserver
2. Access admin: http://127.0.0.1:8000/admin/
3. Check: Users â†’ Authentication Providers
4. Check: Users â†’ User Identities
5. Check: Users â†’ Course Provider Enrollments

-------------------------------------------------------------------
IF YOU SEE ERRORS:
-------------------------------------------------------------------
Error: "column code does not exist"
  â†’ Migrations not run yet. Run: python manage.py migrate

Error: "No module named django"
  â†’ Virtual environment not activated
  â†’ Run: .\venv\Scripts\Activate.ps1

Error: "ModuleNotFoundError"
  â†’ Install requirements: pip install -r requirements.txt

-------------------------------------------------------------------
MIGRATION FILES CREATED:
-------------------------------------------------------------------
users app:
  âœ“ 0002_add_provider_agnostic_models.py
  âœ“ 0003_seed_aicerts_provider.py

learnerships app:
  âœ“ 0006_enhance_courseprovider.py
  âœ“ 0007_set_provider_codes.py

========================================================================
                    READY TO RUN!
========================================================================

Run this command now:  python manage.py migrate

 
---
## Source: backend\database_schema.txt
---

Found 71 tables in public schema.

Table: about_pages
------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('about_pages_id_seq'::regclass)
who_we_are                     character varying(191)    YES        
banner_title                   character varying(191)    YES        
story_title                    character varying(191)    YES        
story_description              text                      YES        
teacher_title                  character varying(191)    YES        
teacher_details                text                      YES        
course_title                   character varying(191)    YES        
course_details                 text                      YES        
student_title                  character varying(191)    YES        
student_details                text                      YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        
image1                         character varying(191)    NO         'public/frontend/infixlmstheme/img/about/1.jpg'::character varying
image2                         character varying(191)    NO         'public/frontend/infixlmstheme/img/about/2.jpg'::character varying
image3                         character varying(191)    NO         'public/frontend/infixlmstheme/img/about/3.jpg'::character varying
image4                         character varying(191)    NO         'public/frontend/infixlmstheme/img/about/counter_bg.png'::character varying


Table: activity_log
-------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('activity_log_id_seq'::regclass)
log_name                       character varying(191)    YES        
description                    text                      NO         
subject_id                     bigint                    YES        
subject_type                   character varying(191)    YES        
causer_id                      bigint                    YES        
causer_type                    character varying(191)    YES        
properties                     text                      YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: bank_payment_requests
----------------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('bank_payment_requests_id_seq'::regclass)
user_id                        integer                   NO         
bank_name                      text                      YES        
account_holder                 text                      YES        
branch_name                    text                      YES        
amount                         text                      YES        
account_number                 text                      YES        
image                          text                      YES        
status                         smallint                  NO         '0'::smallint
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        
account_type                   character varying(191)    NO         'Current Account'::character varying


Table: become_instructors
-------------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('become_instructors_id_seq'::regclass)
section                        character varying(191)    NO         
title                          character varying(191)    NO         
description                    text                      YES        
btn_name                       character varying(191)    YES        
btn_link                       character varying(191)    YES        
icon                           character varying(191)    YES        
image                          character varying(191)    YES        
video                          character varying(191)    YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: billing_details
----------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('billing_details_id_seq'::regclass)
tracking_id                    character varying(191)    NO         
user_id                        bigint                    NO         
first_name                     character varying(191)    YES        
last_name                      character varying(191)    YES        
company_name                   character varying(191)    YES        
country                        character varying(191)    YES        
address1                       character varying(191)    YES        
address2                       character varying(191)    YES        
city                           character varying(191)    YES        
zip_code                       character varying(191)    YES        
phone                          character varying(191)    YES        
email                          character varying(191)    YES        
details                        text                      YES        
payment_method                 text                      YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: business_settings
------------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('business_settings_id_seq'::regclass)
type                           character varying(200)    NO         
status                         boolean                   NO         false
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: carts
------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('carts_id_seq'::regclass)
course_id                      integer                   NO         
user_id                        integer                   NO         
instructor_id                  integer                   NO         
tracking                       character varying(191)    NO         
price                          double precision          NO         
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        
qty                            integer                   NO         1
is_store                       boolean                   NO         false


Table: categories
-----------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('categories_id_seq'::regclass)
name                           character varying(100)    NO         
user_id                        integer                   NO         1
status                         boolean                   NO         true
title                          character varying(191)    YES        
description                    text                      YES        
url                            character varying(191)    YES        
show_home                      boolean                   NO         false
position_order                 integer                   NO         
image                          character varying(191)    YES        
thumbnail                      character varying(191)    YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: chapters
---------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('chapters_id_seq'::regclass)
course_id                      integer                   NO         
name                           character varying(191)    NO         
chapter_no                     integer                   NO         
is_lock                        boolean                   NO         true
unlock_date                    date                      YES        
unlock_days                    integer                   YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: checkouts
----------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('checkouts_id_seq'::regclass)
tracking                       character varying(191)    NO         
user_id                        integer                   NO         
billing_detail_id              bigint                    YES        
package_id                     integer                   YES        
coupon_id                      integer                   YES        
discount                       double precision          NO         '0'::double precision
purchase_price                 double precision          NO         
price                          double precision          NO         
status                         boolean                   NO         false
payment_method                 character varying(191)    YES        
response                       text                      YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: countries
----------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('countries_id_seq'::regclass)
name                           character varying(100)    YES        
iso3                           character varying(10)     YES        
iso2                           character varying(10)     YES        
phonecode                      character varying(30)     YES        
currency                       character varying(30)     YES        
capital                        character varying(50)     YES        
active_status                  smallint                  YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: course_comment_replies
-----------------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('course_comment_replies_id_seq'::regclass)
user_id                        integer                   NO         
course_id                      integer                   NO         
comment_id                     integer                   NO         
status                         boolean                   NO         true
reply                          text                      NO         
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: course_comments
----------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('course_comments_id_seq'::regclass)
user_id                        integer                   NO         
course_id                      integer                   NO         
instructor_id                  integer                   NO         
status                         boolean                   NO         true
comment                        text                      NO         
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: course_enrolleds
-----------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('course_enrolleds_id_seq'::regclass)
tracking                       character varying(191)    YES        '1'::character varying
user_id                        integer                   NO         
course_id                      integer                   NO         
purchase_price                 double precision          NO         
coupon                         character varying(191)    YES        
discount_amount                double precision          NO         '0'::double precision
status                         boolean                   NO         true
reveune                        double precision          NO         '0'::double precision
reason                         text                      YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: course_exercises
-----------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('course_exercises_id_seq'::regclass)
course_id                      integer                   NO         
fileName                       character varying(191)    NO         
file                           character varying(191)    NO         
lock                           boolean                   NO         true
status                         boolean                   NO         true
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: course_reveiws
---------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('course_reveiws_id_seq'::regclass)
user_id                        integer                   NO         
course_id                      integer                   NO         
status                         boolean                   NO         true
comment                        text                      NO         
star                           double precision          NO         '5'::double precision
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: courses
--------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('courses_id_seq'::regclass)
category_id                    integer                   YES        
subcategory_id                 integer                   YES        
quiz_id                        integer                   YES        
class_id                       integer                   YES        
user_id                        integer                   NO         
lang_id                        integer                   NO         
title                          character varying(191)    YES        
slug                           character varying(191)    YES        
duration                       character varying(191)    YES        
image                          character varying(191)    YES        
thumbnail                      character varying(191)    YES        
price                          double precision          NO         '0'::double precision
discount_price                 double precision          YES        
publish                        boolean                   YES        
status                         boolean                   NO         true
level                          integer                   YES        4
trailer_link                   character varying(191)    YES        
host                           character varying(191)    YES        
meta_keywords                  character varying(191)    YES        
meta_description               character varying(191)    YES        
about                          text                      YES        
special_commission             double precision          YES        
total_enrolled                 integer                   NO         0
reveune                        double precision          NO         '0'::double precision
reveiw                         double precision          NO         '0'::double precision
type                           integer                   NO         1
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: currencies
-----------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('currencies_id_seq'::regclass)
name                           character varying(191)    YES        
code                           character varying(191)    YES        
symbol                         character varying(191)    YES        
conversion_rate                double precision          NO         '1'::double precision
status                         boolean                   NO         true
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: date_formats
-------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('date_formats_id_seq'::regclass)
format                         character varying(191)    YES        
normal_view                    character varying(191)    YES        
status                         smallint                  NO         '1'::smallint
created_by                     integer                   YES        1
updated_by                     integer                   YES        1
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: deposit_records
----------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('deposit_records_id_seq'::regclass)
user_id                        integer                   YES        
method                         character varying(191)    YES        
amount                         double precision          YES        
response                       text                      YES        
status                         integer                   NO         1
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: email_settings
---------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('email_settings_id_seq'::regclass)
email_engine_type              character varying(191)    YES        
from_name                      character varying(191)    YES        
from_email                     character varying(191)    YES        
mail_driver                    character varying(191)    YES        
mail_host                      character varying(191)    YES        
mail_port                      character varying(191)    YES        
mail_username                  character varying(191)    YES        
mail_password                  character varying(191)    YES        
mail_encryption                character varying(191)    YES        
active_status                  smallint                  NO         '1'::smallint
api_key                        text                      YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: email_templates
----------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('email_templates_id_seq'::regclass)
act                            character varying(100)    NO         
name                           character varying(191)    NO         
subj                           character varying(191)    NO         
email_body                     text                      NO         
shortcodes                     text                      NO         
status                         boolean                   NO         true
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: failed_jobs
------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('failed_jobs_id_seq'::regclass)
connection                     text                      NO         
queue                          text                      NO         
payload                        text                      NO         
exception                      text                      NO         
failed_at                      timestamp without time zone NO         CURRENT_TIMESTAMP


Table: footer_categories
------------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('footer_categories_id_seq'::regclass)
title                          text                      YES        
description                    text                      YES        
placeholder                    text                      YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: footer_contents
----------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('footer_contents_id_seq'::regclass)
footer_category_id             integer                   NO         
name                           character varying(191)    YES        
icon                           character varying(191)    YES        
link                           character varying(191)    YES        
description                    character varying(191)    YES        
placeholder                    character varying(191)    YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: front_pages
------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('front_pages_id_seq'::regclass)
name                           text                      YES        
title                          text                      YES        
sub_title                      text                      YES        
details                        text                      YES        
slug                           character varying(191)    NO         
status                         smallint                  NO         '1'::smallint
is_static                      smallint                  NO         '1'::smallint
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        
banner                         character varying(191)    YES        


Table: frontend_settings
------------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('frontend_settings_id_seq'::regclass)
section                        character varying(191)    NO         
title                          character varying(191)    NO         
description                    character varying(191)    YES        
btn_name                       character varying(191)    YES        
btn_link                       character varying(191)    YES        
url                            character varying(191)    YES        
icon                           character varying(191)    YES        
status                         smallint                  YES        '1'::smallint
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: general_settings
-----------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('general_settings_id_seq'::regclass)
site_title                     character varying(191)    YES        'Infix LMS'::character varying
company_info                   text                      YES        
zip_code                       character varying(191)    YES        
vat_number                     character varying(191)    YES        
address                        character varying(191)    YES        
phone                          character varying(191)    YES        
email                          character varying(191)    YES        
currency_id                    integer                   YES        2
logo                           character varying(191)    YES        
logo2                          character varying(191)    YES        
favicon                        character varying(191)    YES        
system_version                 character varying(191)    YES        '1.0'::character varying
active_status                  integer                   YES        1
website_url                    character varying(191)    YES        
ttl_rtl                        integer                   NO         2
phone_number_privacy           integer                   NO         1
language_id                    integer                   YES        19
date_format_id                 integer                   YES        1
software_version               character varying(100)    YES        
mail_signature                 character varying(191)    YES        
mail_header                    character varying(191)    YES        
mail_footer                    character varying(191)    YES        
mail_protocol                  character varying(100)    YES        
time_zone_id                   integer                   YES        83
country_id                     integer                   YES        19
city                           character varying(191)    YES        'Dhaka'::character varying
state                          character varying(191)    YES        'Dhaka'::character varying
fb                             character varying(191)    NO         'https://facebook.com/'::character varying
twitter                        character varying(191)    NO         'https://twitter.com/'::character varying
youtube                        character varying(191)    NO         'https://youtube.com/'::character varying
linkedin                       character varying(191)    NO         'https://www.linkedin.com/'::character varying
copyright_text                 character varying(191)    NO         'Copyright ⌐ 2024 InfixLMS. All rights reserved'::character varying
commission                     double precision          NO         '40'::double precision
recapthca                      boolean                   NO         false
recaptcha_key                  character varying(191)    YES        
recaptcha_secret               character varying(191)    YES        
template_id                    smallint                  NO         '3'::smallint
instructor_reg                 boolean                   NO         true
email_template                 text                      YES        
meta_keywords                  text                      YES        
meta_description               text                      YES        
currency_conversion            character varying(191)    NO         'Fixer'::character varying
device_limit                   integer                   NO         0
email_notification             boolean                   NO         false
show_drip                      boolean                   NO         false
AmazonS3                       boolean                   NO         true
BBB                            boolean                   NO         false
Sslcommerz                     boolean                   NO         false
Zoom                           boolean                   NO         true
lat                            character varying(191)    YES        '23.597506547242276'::character varying
lng                            character varying(191)    YES        '58.42824308465575'::character varying
zoom_level                     character varying(191)    YES        '11'::character varying
gmap_key                       character varying(191)    YES        'AIzaSyA7nx22ZmINYk9TGiXDEXGVxghC43Ox6qA'::character varying
fixer_key                      character varying(191)    YES        '0bd244e811264242d56e1759c93a3f1a'::character varying
footer_about_title             character varying(191)    NO         'About'::character varying
footer_about_description       text                      YES        
footer_copy_right              text                      YES        
footer_section_one_title       character varying(191)    NO         'Support Zone'::character varying
footer_section_two_title       character varying(191)    NO         'Company Info'::character varying
footer_section_three_title     character varying(191)    NO         'Explore Services'::character varying
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        
system_domain                  character varying(191)    YES        
system_activated_date          character varying(191)    YES        
last_updated_date              character varying(191)    YES        


Table: home_contents
--------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('home_contents_id_seq'::regclass)
slider_title                   character varying(191)    YES        
slider_text                    character varying(191)    YES        
testimonial_title              character varying(191)    YES        
active_status                  smallint                  NO         '1'::smallint
created_by                     integer                   YES        1
updated_by                     integer                   YES        1
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        
category_title                 character varying(191)    NO         'Find videos courses on almost any topic to build career.'::character varying
category_sub_title             character varying(191)    NO         'Enjoy lifetime access to courses on our website and app.'::character varying
instructor_banner              character varying(191)    NO         'public/frontend/infixlmstheme/img/banner/cta_bg.jpg'::character varying
instructor_title               character varying(191)    NO         'Limitless learning and more possibilities'::character varying
instructor_sub_title           character varying(191)    NO         'Choose from over 100,000 online video courses with new'::character varying
course_title                   character varying(191)    NO         'Top Online Courses'::character varying
course_sub_title               character varying(191)    NO         'The worldÆs largest selection of courses choose from 130,000 online video courses with new additions published every month'::character varying
best_category_banner           character varying(191)    NO         'public/frontend/infixlmstheme/img/banner/backage_bg.jpg'::character varying
best_category_title            character varying(191)    NO         'Online Learning from the WorldÆs best categories'::character varying
best_category_sub_title        character varying(191)    NO         'Choose from over 100,000 online video courses with new additions published every month'::character varying
quiz_title                     character varying(191)    NO         'Explore popular Quizzes'::character varying
testimonial_sub_title          character varying(191)    NO         'The worldÆs largest selection of courses choose from 130,000 online video courses with new additions published every month'::character varying
article_title                  character varying(191)    NO         'Articles & News'::character varying
article_sub_title              character varying(191)    NO         'The worldÆs largest selection of courses choose from 130,000 online video courses with new additions published every month'::character varying
subscribe_logo                 character varying(191)    NO         'public/frontend/infixlmstheme/img/book.png'::character varying
subscribe_title                character varying(191)    NO         'Keep up to date ù Get e-mail updates'::character varying
subscribe_sub_title            character varying(191)    NO         'Stay tuned for the latest company news.'::character varying
course_page_title              character varying(191)    NO         'Courses'::character varying
course_page_sub_title          character varying(191)    NO         'Join the Millions for better learning.'::character varying
course_page_banner             character varying(191)    NO         'public/frontend/infixlmstheme/img/banner/bradcam_bg_1.jpg'::character varying
class_page_title               character varying(191)    NO         'Classes'::character varying
class_page_sub_title           character varying(191)    NO         'Join the Millions for better learning.'::character varying
class_page_banner              character varying(191)    NO         'public/frontend/infixlmstheme/img/banner/bradcam_bg_2.jpg'::character varying
quiz_page_title                character varying(191)    NO         'Quizzes'::character varying
quiz_page_sub_title            character varying(191)    NO         'Join the Millions for better learning.'::character varying
quiz_page_banner               character varying(191)    NO         'public/frontend/infixlmstheme/img/banner/bradcam_bg_3.jpg'::character varying
instructor_page_title          character varying(191)    NO         'Instructor'::character varying
instructor_page_sub_title      character varying(191)    NO         'Start your education Career with us.'::character varying
instructor_page_banner         character varying(191)    NO         'public/frontend/infixlmstheme/img/banner/bradcam_bg_4.jpg'::character varying
contact_page_title             character varying(191)    NO         'Contact Us'::character varying
contact_sub_title              character varying(191)    NO         'WeÆre here with you every step way!'::character varying
contact_page_banner            character varying(191)    NO         'public/frontend/infixlmstheme/img/banner/bradcam_bg_5.jpg'::character varying
about_page_title               character varying(191)    NO         'About Company'::character varying
about_sub_title                character varying(191)    NO         'The leading global marketplace.'::character varying
about_page_banner              character varying(191)    NO         'public/frontend/infixlmstheme/img/banner/bradcam_bg_6.jpg'::character varying
become_instructor_title        character varying(191)    NO         'Become a Instructor.'::character varying
become_instructor_sub_title    character varying(191)    NO         'Teach what you love. Corrector gives you the tools to create a course .'::character varying
become_instructor_logo         character varying(191)    NO         'public/frontend/infixlmstheme/img/services/1.png'::character varying
slider_banner                  character varying(191)    NO         'public/frontend/infixlmstheme/img/banner/banner.jpg'::character varying
show_key_feature               boolean                   NO         true
key_feature_title1             character varying(191)    NO         '50K+ Online Courses'::character varying
key_feature_subtitle1          character varying(191)    NO         'Enjoy lifetime access to courses'::character varying
key_feature_logo1              character varying(191)    NO         'public/frontend/infixlmstheme/img/svg/course_1.svg'::character varying
key_feature_link1              character varying(191)    YES        
key_feature_title2             character varying(191)    NO         'Teacher directory'::character varying
key_feature_subtitle2          character varying(191)    NO         'Learn from industry experts'::character varying
key_feature_logo2              character varying(191)    NO         'public/frontend/infixlmstheme/img/svg/course_2.svg'::character varying
key_feature_link2              character varying(191)    YES        
key_feature_title3             character varying(191)    NO         'Unlimited access'::character varying
key_feature_subtitle3          character varying(191)    NO         'Learn on your schedule'::character varying
key_feature_logo3              character varying(191)    NO         'public/frontend/infixlmstheme/img/svg/course_3.svg'::character varying
key_feature_link3              character varying(191)    YES        


Table: hr_departments
---------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('hr_departments_id_seq'::regclass)
name                           character varying(191)    NO         
details                        character varying(191)    YES        
user_id                        character varying(191)    YES        
status                         boolean                   NO         true
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: instructor_payouts
-------------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('instructor_payouts_id_seq'::regclass)
instructor_id                  integer                   NO         
reveune                        double precision          NO         '0'::double precision
status                         boolean                   NO         false
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: ip_blocks
----------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('ip_blocks_id_seq'::regclass)
ip_address                     text                      NO         
reason                         text                      YES        
status                         smallint                  NO         '1'::smallint
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: languages
----------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('languages_id_seq'::regclass)
code                           character varying(191)    NO         
name                           character varying(191)    NO         
native                         character varying(191)    NO         
rtl                            smallint                  NO         '0'::smallint
status                         smallint                  NO         '1'::smallint
json_exist                     smallint                  NO         '0'::smallint
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: lesson_completes
-----------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('lesson_completes_id_seq'::regclass)
course_id                      bigint                    NO         
chapter_id                     bigint                    NO         
lesson_id                      bigint                    NO         
user_id                        bigint                    NO         
status                         integer                   NO         1
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: lessons
--------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('lessons_id_seq'::regclass)
course_id                      integer                   NO         
chapter_id                     integer                   NO         
quiz_id                        integer                   YES        
name                           character varying(191)    YES        
description                    text                      YES        
video_url                      character varying(191)    YES        
host                           character varying(191)    YES        
duration                       character varying(191)    YES        
is_lock                        boolean                   NO         true
is_quiz                        boolean                   NO         false
unlock_date                    date                      YES        
unlock_days                    integer                   YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: login_pages
------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('login_pages_id_seq'::regclass)
title                          text                      NO         
banner                         text                      NO         
slogans1                       text                      NO         
slogans2                       text                      NO         
slogans3                       text                      NO         
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: messages
---------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('messages_id_seq'::regclass)
sender_id                      integer                   YES        
reciever_id                    integer                   YES        
message                        text                      NO         
type                           boolean                   NO         true
seen                           boolean                   NO         false
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: migrations
-----------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('migrations_id_seq'::regclass)
migration                      character varying(191)    NO         
batch                          integer                   NO         


Table: notifications
--------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             uuid                      NO         
course_id                      integer                   YES        
user_id                        integer                   YES        
author_id                      integer                   YES        
message_id                     integer                   YES        
course_comment_id              integer                   YES        
course_review_id               integer                   YES        
course_enrolled_id             integer                   YES        
status                         boolean                   YES        false
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: oauth_access_tokens
--------------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             character varying(100)    NO         
user_id                        bigint                    YES        
client_id                      bigint                    NO         
name                           character varying(191)    YES        
scopes                         text                      YES        
revoked                        boolean                   NO         
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        
expires_at                     timestamp without time zone YES        


Table: oauth_auth_codes
-----------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             character varying(100)    NO         
user_id                        bigint                    NO         
client_id                      bigint                    NO         
scopes                         text                      YES        
revoked                        boolean                   NO         
expires_at                     timestamp without time zone YES        


Table: oauth_clients
--------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('oauth_clients_id_seq'::regclass)
user_id                        bigint                    YES        
name                           character varying(191)    NO         
secret                         character varying(100)    YES        
provider                       character varying(191)    YES        
redirect                       text                      NO         
personal_access_client         boolean                   NO         
password_client                boolean                   NO         
revoked                        boolean                   NO         
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: oauth_personal_access_clients
------------------------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('oauth_personal_access_clients_id_seq'::regclass)
client_id                      bigint                    NO         
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: oauth_refresh_tokens
---------------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             character varying(100)    NO         
access_token_id                character varying(100)    NO         
revoked                        boolean                   NO         
expires_at                     timestamp without time zone YES        


Table: offline_payments
-----------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('offline_payments_id_seq'::regclass)
user_id                        integer                   NO         
role_id                        integer                   NO         
amount                         double precision          NO         
after_bal                      double precision          NO         
status                         boolean                   NO         true
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: orders
-------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('orders_id_seq'::regclass)
user_id                        character varying(191)    NO         
tracking                       character varying(191)    YES        
name                           character varying(191)    YES        
email                          character varying(191)    YES        
phone                          character varying(191)    YES        
amount                         double precision          YES        
address                        text                      YES        
status                         character varying(191)    YES        
transaction_id                 character varying(191)    YES        
currency                       character varying(191)    YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: pages
------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('pages_id_seq'::regclass)
title                          character varying(191)    NO         
slug                           character varying(191)    NO         
description                    text                      YES        
heading                        text                      YES        
breadcumb_image                character varying(191)    YES        
status                         integer                   NO         1
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: password_resets
----------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('password_resets_id_seq'::regclass)
email                          character varying(191)    YES        
user_id                        bigint                    YES        
token                          character varying(191)    YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: payment_methods
----------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('payment_methods_id_seq'::regclass)
method                         character varying(191)    NO         
type                           character varying(191)    YES        
active_status                  smallint                  NO         '1'::smallint
module_status                  smallint                  NO         '0'::smallint
logo                           text                      YES        
created_by                     integer                   YES        1
updated_by                     integer                   YES        1
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: pesapal_payments
-----------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('pesapal_payments_id_seq'::regclass)
first_name                     character varying(191)    YES        
last_name                      character varying(191)    YES        
phone_number                   bigint                    YES        
email                          text                      YES        
amount                         text                      NO         
currency                       character varying(191)    NO         
reference                      character varying(191)    NO         
description                    text                      NO         
status                         text                      YES        
tracking_id                    text                      YES        
payment_method                 character varying(191)    YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: privacy_policies
-----------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('privacy_policies_id_seq'::regclass)
description                    text                      YES        
general                        text                      YES        
personal_data                  text                      YES        
voluntary_disclosure           text                      YES        
children_privacy               text                      YES        
information_about_cookies      text                      YES        
thirt_party_adv                text                      YES        
other_sites                    text                      YES        
teacher                        text                      YES        
student                        text                      YES        
business_transfer              text                      YES        
status                         smallint                  NO         '1'::smallint
created_by                     integer                   YES        1
updated_by                     integer                   YES        1
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: recentview_courses
-------------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('recentview_courses_id_seq'::regclass)
user_id                        bigint                    YES        
course_id                      bigint                    YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: social_links
-------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('social_links_id_seq'::regclass)
icon                           character varying(191)    NO         
name                           character varying(191)    NO         
link                           character varying(191)    NO         
topbar                         boolean                   NO         false
footer                         boolean                   NO         true
status                         boolean                   NO         true
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: sponsors
---------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('sponsors_id_seq'::regclass)
title                          character varying(191)    NO         
image                          character varying(191)    NO         
status                         boolean                   NO         true
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: staff_documents
----------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('staff_documents_id_seq'::regclass)
staff_id                       bigint                    NO         '1'::bigint
name                           character varying(255)    YES        
documents                      character varying(255)    YES        
created_by                     bigint                    YES        
updated_by                     bigint                    YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: staffs
-------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('staffs_id_seq'::regclass)
employee_id                    character varying(50)     YES        
user_id                        integer                   YES        1
department_id                  integer                   YES        1
showroom_id                    integer                   YES        1
warehouse_id                   integer                   YES        1
phone                          character varying(20)     YES        
bank_name                      character varying(255)    YES        
bank_branch_name               character varying(255)    YES        
bank_account_name              character varying(255)    YES        
bank_account_no                character varying(255)    YES        
current_address                character varying(255)    YES        
permanent_address              character varying(255)    YES        
basic_salary                   character varying(255)    YES        
employment_type                character varying(150)    YES        
opening_balance                double precision          YES        '0'::double precision
provisional_months             smallint                  NO         '0'::smallint
date_of_joining                date                      YES        
date_of_birth                  date                      YES        
leave_applicable_date          date                      YES        
carry_forward                  integer                   NO         0
is_carry_active                boolean                   NO         false
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        
deleted_at                     timestamp without time zone YES        


Table: sub_categories
---------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('sub_categories_id_seq'::regclass)
category_id                    integer                   YES        
name                           character varying(191)    YES        
image                          character varying(191)    YES        
status                         boolean                   YES        true
show_home                      boolean                   YES        false
position_order                 integer                   YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: subscriptions
--------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('subscriptions_id_seq'::regclass)
email                          character varying(100)    NO         
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: testimonials
-------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('testimonials_id_seq'::regclass)
body                           text                      YES        
author                         character varying(191)    YES        
profession                     character varying(191)    YES        
image                          character varying(191)    YES        
star                           integer                   NO         5
status                         integer                   NO         1
created_by                     integer                   YES        1
updated_by                     integer                   YES        1
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: themes
-------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('themes_id_seq'::regclass)
user_id                        bigint                    YES        
name                           character varying(191)    NO         
title                          character varying(191)    NO         
image                          character varying(191)    NO         
version                        character varying(191)    NO         
folder_path                    character varying(191)    NO         'infixlmstheme'::character varying
live_link                      character varying(191)    NO         '#'::character varying
description                    text                      NO         
is_active                      boolean                   NO         
status                         boolean                   NO         
tags                           text                      YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: time_zones
-----------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('time_zones_id_seq'::regclass)
code                           character varying(191)    YES        
time_zone                      character varying(191)    YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: topic_reports
--------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('topic_reports_id_seq'::regclass)
report_by                      integer                   NO         
report_for                     integer                   NO         
status                         integer                   NO         0
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: user_logins
------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('user_logins_id_seq'::regclass)
user_id                        bigint                    NO         
ip                             character varying(191)    YES        
os                             character varying(191)    YES        
browser                        character varying(191)    YES        
token                          character varying(191)    NO         
login_at                       timestamp without time zone NO         
logout_at                      timestamp without time zone YES        
location                       text                      YES        
status                         boolean                   NO         true
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: users
------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('users_id_seq'::regclass)
role_id                        integer                   NO         3
name                           character varying(191)    NO         
photo                          character varying(191)    YES        
image                          character varying(191)    YES        
avatar                         character varying(191)    YES        
mobile_verified_at             timestamp without time zone YES        
email_verified_at              timestamp without time zone YES        
notification_preference        character varying(191)    NO         'mail'::character varying
is_active                      boolean                   NO         true
username                       character varying(100)    YES        
email                          character varying(100)    NO         
email_verify                   character varying(191)    NO         '0'::character varying
password                       character varying(191)    NO         
headline                       character varying(191)    YES        
phone                          character varying(100)    YES        
address                        character varying(191)    YES        
city                           character varying(191)    YES        '1374'::character varying
country                        character varying(191)    YES        '19'::character varying
zip                            character varying(191)    YES        
dob                            character varying(191)    YES        
about                          text                      YES        
short_details                  text                      YES        
facebook                       character varying(191)    YES        
twitter                        character varying(191)    YES        
linkedin                       character varying(191)    YES        
instagram                      character varying(191)    YES        
youtube                        character varying(191)    YES        
subscribe                      integer                   NO         0
provider                       character varying(191)    YES        
provider_id                    character varying(191)    YES        
language_id                    character varying(191)    NO         '19'::character varying
language_code                  character varying(191)    NO         'en'::character varying
language_name                  character varying(191)    NO         'English'::character varying
status                         boolean                   NO         true
balance                        double precision          NO         '0'::double precision
currency_id                    integer                   NO         112
special_commission             integer                   NO         1
payout                         character varying(191)    NO         'PayPal'::character varying
payout_icon                    character varying(191)    NO         'public/uploads/payout/pay_1.png'::character varying
payout_email                   character varying(191)    NO         'demo@paypal.com'::character varying
referral                       character varying(10)     YES        
added_by                       boolean                   NO         false
zoom_api_key_of_user           character varying(191)    YES        
zoom_api_serect_of_user        character varying(191)    YES        
remember_token                 character varying(100)    YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        
bank_name                      character varying(191)    YES        
branch_name                    character varying(191)    YES        
bank_account_number            character varying(191)    YES        
account_holder_name            character varying(191)    YES        
bank_type                      character varying(191)    YES        


Table: version_histories
------------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('version_histories_id_seq'::regclass)
version                        character varying(191)    YES        
release_date                   character varying(191)    YES        
url                            character varying(191)    YES        
notes                          character varying(191)    YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: vimeos
-------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('vimeos_id_seq'::regclass)
vimeo_app_id                   character varying(191)    YES        
vimeo_client                   character varying(191)    YES        
vimeo_secret                   character varying(191)    YES        
vimeo_access                   character varying(191)    YES        
active_status                  smallint                  NO         '1'::smallint
created_by                     integer                   YES        1
updated_by                     integer                   YES        1
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: withdraws
----------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('withdraws_id_seq'::regclass)
instructor_id                  integer                   NO         
amount                         double precision          NO         
status                         boolean                   NO         false
method                         character varying(191)    NO         
issueDate                      timestamp without time zone YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: work_processes
---------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             integer                   NO         nextval('work_processes_id_seq'::regclass)
title                          character varying(191)    NO         
description                    text                      NO         
status                         boolean                   NO         true
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: zoom_meeting_users
-------------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('zoom_meeting_users_id_seq'::regclass)
meeting_id                     bigint                    YES        
user_id                        bigint                    YES        
host                           smallint                  NO         '0'::smallint
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: zoom_meetings
--------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('zoom_meetings_id_seq'::regclass)
class_id                       integer                   YES        
created_by                     integer                   NO         1
instructor_id                  integer                   NO         1
meeting_id                     character varying(191)    YES        
password                       character varying(191)    YES        
start_time                     timestamp without time zone YES        
end_time                       timestamp without time zone YES        
topic                          character varying(191)    YES        
description                    text                      YES        
attached_file                  character varying(191)    YES        
date_of_meeting                character varying(191)    YES        
time_of_meeting                character varying(191)    YES        
meeting_duration               character varying(191)    YES        
join_before_host               boolean                   YES        
host_video                     boolean                   YES        
participant_video              boolean                   YES        
mute_upon_entry                boolean                   YES        
waiting_room                   boolean                   YES        
audio                          character varying(191)    NO         'both'::character varying
auto_recording                 character varying(191)    NO         'none'::character varying
approval_type                  character varying(191)    NO         '0'::character varying
is_recurring                   boolean                   YES        
recurring_type                 smallint                  YES        
recurring_repect_day           smallint                  YES        
recurring_end_date             character varying(191)    YES        
status                         boolean                   NO         true
updated_by                     bigint                    YES        
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


Table: zoom_settings
--------------------
Column                         Type                      Nullable   Default
------------------------------ ------------------------- ---------- --------------------
id                             bigint                    NO         nextval('zoom_settings_id_seq'::regclass)
user_id                        integer                   NO         1
package_id                     smallint                  NO         '1'::smallint
host_video                     boolean                   NO         false
participant_video              boolean                   NO         false
join_before_host               boolean                   NO         false
audio                          character varying(191)    NO         'both'::character varying
auto_recording                 character varying(191)    NO         'none'::character varying
approval_type                  smallint                  NO         '0'::smallint
mute_upon_entry                boolean                   NO         false
waiting_room                   boolean                   NO         false
created_at                     timestamp without time zone YES        
updated_at                     timestamp without time zone YES        


 
---
## Source: backend\LOGIN_CREDENTIALS.txt
---

===============================================================================
LEARNERSHIP DATA SEEDING - LOGIN CREDENTIALS
===============================================================================

QUICK ACCESS CREDENTIALS FOR TESTING
Generated: 2026-01-28

===============================================================================
INSTRUCTORS (10 Total) - Password: Instructor@2026
===============================================================================

1.  instructor_mbeki_1@hosiacademy.co.za        | Dr. Thabo Mbeki
2.  instructor_kgosana_2@hosiacademy.co.za      | Dr. Naledi Kgosana
3.  instructor_dlamini_3@hosiacademy.co.za      | Prof. Sipho Dlamini
4.  instructor_mokoena_4@hosiacademy.co.za      | Dr. Lerato Mokoena
5.  instructor_nkosi_5@hosiacademy.co.za        | Prof. Zanele Nkosi
6.  instructor_sekhaba_6@hosiacademy.co.za      | Dr. Mpho Sekhaba
7.  instructor_zulu_7@hosiacademy.co.za         | Dr. Thandiwe Zulu
8.  instructor_molefe_8@hosiacademy.co.za       | Prof. Kagiso Molefe
9.  instructor_ndlovu_9@hosiacademy.co.za       | Dr. Lindiwe Ndlovu
10. instructor_mthembu_10@hosiacademy.co.za     | Prof. Bongani Mthembu

===============================================================================
LEARNERS (100 Total) - Password: Learner@2026
===============================================================================

Format: firstname.lastname.programmeID.number@learner.hosiacademy.co.za

Examples:
- karabo.mbatha.22.10@learner.hosiacademy.co.za
- zanele.cele.13.1@learner.hosiacademy.co.za
- thabo.dlamini.14.5@learner.hosiacademy.co.za
- lerato.nkosi.15.3@learner.hosiacademy.co.za

(100 unique learner accounts created)

===============================================================================
IMPORTANT NOTES
===============================================================================

âœ… All 100 learners are enrolled and visible in Student/Learner portal
âœ… All enrollments have confirmed status (payment completed)
âœ… Each programme has 10 enrolled learners
âœ… Each programme has 1 assigned instructor
âœ… All accounts are active with verified emails

===============================================================================
USAGE
===============================================================================

To query all learners:
cd /mnt/c/Users/HosiTech/lms-monorepo/backend
venv/Scripts/python.exe manage.py shell -c "from apps.users.models import User; [print(u.email) for u in User.objects.filter(role_id=3)]"

To query all instructors:
venv/Scripts/python.exe manage.py shell -c "from apps.users.models import User; [print(u.email) for u in User.objects.filter(role_id=2)]"

===============================================================================
