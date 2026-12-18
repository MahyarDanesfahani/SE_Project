# نمودارهای UML سامانه ZU Assistant

این سند، نمودارهای اصلی موردنیاز نسخه فعلی پروژه را بر اساس معماری Modular Monolith، مدل‌های SQLAlchemy و نیازمندی‌های `SRS_README.md` نگهداری می‌کند.

> نمودارها با Mermaid نوشته شده‌اند و در GitHub، GitLab، VS Code و بسیاری از Markdown Viewerها قابل مشاهده هستند.

## 1. نمودار معماری منطقی

```mermaid
flowchart LR
    Browser[وب‌اپلیکیشن Next.js و RTL]
    API[FastAPI API]
    Auth[Identity و RBAC]
    Academic[Curriculum و Academic Records]
    Planning[Offerings و Schedule Optimizer]
    Student[Grades و Dashboard]
    Support[Announcements، Notifications، Feedback]
    Integrations[Meal Adapter و AI Provider]
    DB[(SQLite محلی / PostgreSQL)]
    External[سامانه‌های بیرونی دانشگاه]

    Browser --> API
    API --> Auth
    API --> Academic
    API --> Planning
    API --> Student
    API --> Support
    API --> Integrations
    Auth --> DB
    Academic --> DB
    Planning --> DB
    Student --> DB
    Support --> DB
    Integrations --> DB
    Integrations -. پورتال تغذیه و سرویس AI .-> External
```

## 2. نمودار بازیگران و موارد کاربرد

```mermaid
flowchart LR
    Student([دانشجو])
    Admin([مدیر دانشگاه])
    Portal([پورتال تغذیه دانشگاه])
    AI([ارائه‌دهنده هوش مصنوعی])

    subgraph ZU[سامانه ZU Assistant]
        Login((ثبت‌نام و ورود))
        Profile((مدیریت پروفایل))
        Curriculum((مدیریت چارت و دروس))
        Schedule((ساخت سناریوی انتخاب واحد))
        Grades((ثبت نمره و محاسبه معدل))
        Calendar((مشاهده تقویم و وظایف))
        Meal((مشاهده غذا و درخواست رزرو))
        Notice((مشاهده اطلاعیه‌ها))
        Survey((پاسخ به نظرسنجی استاد))
        Chat((گفت‌وگو با دستیار AI))
        Manage((مدیریت داده‌های دانشگاه))
    end

    Student --> Login
    Student --> Profile
    Student --> Curriculum
    Student --> Schedule
    Student --> Grades
    Student --> Calendar
    Student --> Meal
    Student --> Notice
    Student --> Survey
    Student --> Chat
    Admin --> Manage
    Manage --> Notice
    Manage --> Meal
    Manage --> Survey
    Meal -. adapter .-> Portal
    Chat -. provider boundary .-> AI
```

## 3. نمودار کلاس دامنه و روابط موجودیت‌ها

```mermaid
classDiagram
    class University {
        +UUID id
        +string name
        +string code
        +bool is_active
    }
    class User {
        +UUID id
        +string email
        +string password_hash
        +string role
        +UUID university_id
    }
    class StudentProfile {
        +UUID id
        +UUID user_id
        +string full_name
        +string student_number
        +string field_of_study
    }
    class AuthSession {
        +UUID id
        +UUID user_id
        +string refresh_token_hash
        +datetime expires_at
        +datetime revoked_at
    }
    class Curriculum {
        +UUID id
        +UUID owner_user_id
        +UUID university_id
        +string title
        +string major
    }
    class CurriculumCourse {
        +UUID curriculum_id
        +UUID course_id
        +int semester_number
        +CourseStatus status
    }
    class Course {
        +UUID id
        +string code
        +string title
        +int credits
    }
    class CoursePrerequisite {
        +UUID course_id
        +UUID prerequisite_course_id
        +string relation_type
    }
    class StudentCourseRecord {
        +UUID user_id
        +UUID course_id
        +string status
        +int grade
    }
    class GradeRecord {
        +UUID user_id
        +UUID course_id
        +string term_title
        +decimal grade
        +bool is_verified
    }
    class Term {
        +UUID id
        +UUID university_id
        +string title
        +string academic_year
        +int semester_number
    }
    class CourseOffering {
        +UUID id
        +UUID owner_user_id
        +UUID term_id
        +UUID course_id
        +string section
        +string instructor
    }
    class ClassSession {
        +UUID id
        +UUID offering_id
        +int weekday
        +time start_time
        +time end_time
        +string room
    }
    class ScheduleScenario {
        +UUID id
        +UUID owner_user_id
        +UUID term_id
        +string name
        +int score
    }
    class ScheduleScenarioItem {
        +UUID scenario_id
        +UUID offering_id
    }
    class Exam {
        +UUID id
        +UUID owner_user_id
        +UUID course_id
        +datetime starts_at
        +string location
    }
    class Task {
        +UUID id
        +UUID owner_user_id
        +UUID course_id
        +string title
        +datetime due_at
        +bool is_done
    }
    class Announcement {
        +UUID id
        +UUID university_id
        +string title
        +string source_url
        +datetime published_at
    }
    class TeacherSurvey {
        +UUID id
        +UUID owner_user_id
        +UUID course_id
        +string teacher_name
        +bool is_active
    }
    class SurveyQuestion {
        +UUID id
        +UUID survey_id
        +string text
        +int order_number
    }
    class SurveyResponse {
        +UUID id
        +UUID survey_id
        +UUID respondent_user_id
        +JSON answers
    }
    class MealMenuItem {
        +UUID id
        +UUID university_id
        +date service_date
        +string meal_type
        +string title
    }
    class MealReservation {
        +UUID id
        +UUID user_id
        +UUID menu_item_id
        +MealReservationStatus status
        +string external_reference
    }
    class Notification {
        +UUID id
        +UUID user_id
        +string title
        +string channel
        +bool is_read
    }
    class AIConversation {
        +UUID id
        +UUID user_id
        +datetime created_at
    }
    class AIMessage {
        +UUID id
        +UUID conversation_id
        +string role
        +string content
        +string provider
    }
    class AuditLog {
        +UUID id
        +UUID actor_user_id
        +string action
        +string resource_type
        +string result
    }

    University "1" --> "0..*" User : university
    User "1" --> "0..1" StudentProfile : profile
    User "1" --> "0..*" AuthSession : refresh sessions
    User "1" --> "0..*" Curriculum : owns
    Curriculum "1" *-- "0..*" CurriculumCourse : contains
    CurriculumCourse "*" --> "1" Course : references
    Course "1" --> "0..*" CoursePrerequisite : target
    CoursePrerequisite "*" --> "1" Course : prerequisite
    User "1" --> "0..*" StudentCourseRecord : academic history
    StudentCourseRecord "*" --> "1" Course : course
    User "1" --> "0..*" GradeRecord : grades
    GradeRecord "*" --> "1" Course : course
    University "1" --> "0..*" Term : offers
    Term "1" --> "0..*" CourseOffering : includes
    CourseOffering "*" --> "1" Course : course
    CourseOffering "1" *-- "0..*" ClassSession : sessions
    User "1" --> "0..*" CourseOffering : owns
    User "1" --> "0..*" ScheduleScenario : creates
    ScheduleScenario "1" *-- "0..*" ScheduleScenarioItem : items
    ScheduleScenarioItem "*" --> "1" CourseOffering : selects
    User "1" --> "0..*" Exam : owns
    Exam "*" --> "1" Course : course
    User "1" --> "0..*" Task : owns
    Task "*" --> "0..1" Course : related course
    University "1" --> "0..*" Announcement : publishes
    User "1" --> "0..*" TeacherSurvey : creates
    TeacherSurvey "1" *-- "1..*" SurveyQuestion : questions
    TeacherSurvey "1" --> "0..*" SurveyResponse : receives
    User "1" --> "0..*" SurveyResponse : submits
    University "1" --> "0..*" MealMenuItem : menu
    MealMenuItem "1" --> "0..*" MealReservation : reservations
    User "1" --> "0..*" MealReservation : makes
    User "1" --> "0..*" Notification : receives
    User "1" --> "0..*" AIConversation : starts
    AIConversation "1" *-- "0..*" AIMessage : messages
    User "1" --> "0..*" AuditLog : actor
```

## 4. نمودار توالی ورود و بارگذاری داشبورد

```mermaid
sequenceDiagram
    actor Student as دانشجو
    participant Web as Next.js Web
    participant API as FastAPI
    participant Auth as Identity Module
    participant DB as Database
    Student->>Web: ورود با ایمیل و رمز
    Web->>API: POST /api/v1/auth/login
    API->>Auth: اعتبارسنجی اطلاعات
    Auth->>DB: یافتن User و بررسی رمز
    DB-->>Auth: User
    Auth->>DB: ایجاد AuthSession
    Auth-->>API: access_token + refresh_token
    API-->>Web: 200 TokenResponse
    Web->>API: GET /api/v1/dashboard با Bearer Token
    API->>Auth: استخراج کاربر جاری
    Auth->>DB: بررسی توکن و User
    DB-->>Auth: User
    API->>DB: خواندن نمره، امتحان، وظیفه و اطلاعیه
    DB-->>API: داده‌های داشبورد
    API-->>Web: DashboardResponse
    Web-->>Student: نمایش داشبورد دانشجو
```

## 5. نمودار توالی تولید سناریوی انتخاب واحد

```mermaid
sequenceDiagram
    actor Student as دانشجو
    participant Web as Next.js Web
    participant API as Offerings Router
    participant Optimizer as Schedule Optimizer
    participant DB as Database
    Student->>Web: انتخاب ترم و گروه دروس
    Web->>API: POST /api/v1/offerings/schedule/generate
    API->>DB: دریافت CourseOffering و ClassSession
    DB-->>API: گروه‌ها و زمان کلاس‌ها
    API->>Optimizer: تولید ترکیب‌های ممکن
    Optimizer->>Optimizer: حذف تداخل زمانی
    Optimizer->>Optimizer: اعمال پیش‌نیازها و محدودیت واحد
    Optimizer-->>API: سناریوهای معتبر و امتیازها
    API-->>Web: GenerateScheduleResponse
    Web-->>Student: نمایش و مقایسه سناریوها
```

## 6. نمودار استقرار نسخه محلی و تولیدی

```mermaid
flowchart TB
    subgraph Local[محیط توسعه محلی]
        Browser1[Browser]
        Next1[Next.js :3000]
        API1[Uvicorn FastAPI :8000]
        SQLite[(SQLite)]
        Browser1 --> Next1
        Next1 --> API1
        API1 --> SQLite
    end

    subgraph Production[استقرار پیشنهادی]
        Browser2[Browser]
        Proxy[Reverse Proxy / HTTPS]
        Next2[Web Container]
        API2[API Container]
        Postgres[(PostgreSQL)]
        Browser2 --> Proxy
        Proxy --> Next2
        Proxy --> API2
        API2 --> Postgres
    end
```

## 7. نگاشت نمودارها به کد

| بخش UML | محل پیاده‌سازی |
|---|---|
| هویت، پروفایل و نشست | `backend/app/models/identity.py` و `backend/app/modules/identity/` |
| چارت، درس، پیش‌نیاز و سوابق | `backend/app/models/curriculum.py` و `backend/app/modules/curriculum/` |
| ترم، ارائه درس و برنامه | `backend/app/models/offering.py` و `backend/app/modules/offerings/` |
| امتحان و وظیفه | `backend/app/models/planning.py` و `backend/app/modules/planning/` |
| اطلاعیه، اعلان و نظرسنجی | مدل‌ها و ماژول‌های `announcements`، `notifications` و `feedback` |
| تغذیه | `backend/app/models/meal.py` و `backend/app/modules/meal/` |
| دستیار AI و ممیزی | `backend/app/models/ai.py`، `audit.py` و ماژول‌های متناظر |
| رابط کاربری | `frontend/app/` و `frontend/lib/auth.ts` |

