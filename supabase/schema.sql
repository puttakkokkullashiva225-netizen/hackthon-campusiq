create extension if not exists "uuid-ossp";

-- ─────────────────────────────────────────
-- PROFILES (extends Supabase auth.users)
-- ─────────────────────────────────────────
create table profiles (
  id uuid references auth.users(id) on delete cascade primary key,
  name text not null,
  email text not null,
  role text default 'student' check (role in ('student','faculty','admin')),
  branch text,
  year integer,
  gpa numeric(3,2),
  skills text[],
  avatar_url text,
  created_at timestamptz default now()
);

-- ─────────────────────────────────────────
-- COURSES
-- ─────────────────────────────────────────
create table courses (
  id uuid default uuid_generate_v4() primary key,
  name text not null,
  code text not null,
  faculty_id uuid references profiles(id),
  schedule jsonb,
  created_at timestamptz default now()
);

-- ─────────────────────────────────────────
-- ASSIGNMENTS
-- ─────────────────────────────────────────
create table assignments (
  id uuid default uuid_generate_v4() primary key,
  course_id uuid references courses(id) on delete cascade,
  title text not null,
  description text,
  due_date timestamptz not null,
  max_marks integer default 100,
  created_at timestamptz default now()
);

-- ─────────────────────────────────────────
-- SUBMISSIONS
-- ─────────────────────────────────────────
create table submissions (
  id uuid default uuid_generate_v4() primary key,
  assignment_id uuid references assignments(id) on delete cascade,
  student_id uuid references profiles(id) on delete cascade,
  submitted_at timestamptz default now(),
  grade numeric(5,2),
  feedback text,
  file_url text,
  status text default 'submitted' check (status in ('submitted','graded','late'))
);

-- ─────────────────────────────────────────
-- ATTENDANCE
-- ─────────────────────────────────────────
create table attendance (
  id uuid default uuid_generate_v4() primary key,
  student_id uuid references profiles(id) on delete cascade,
  course_id uuid references courses(id) on delete cascade,
  date date not null,
  status text default 'present' check (status in ('present','absent','late')),
  created_at timestamptz default now()
);

-- ─────────────────────────────────────────
-- FEE RECORDS
-- ─────────────────────────────────────────
create table fee_records (
  id uuid default uuid_generate_v4() primary key,
  student_id uuid references profiles(id) on delete cascade,
  amount numeric(10,2) not null,
  due_date timestamptz not null,
  paid_at timestamptz,
  status text default 'pending' check (status in ('pending','paid','overdue')),
  description text,
  created_at timestamptz default now()
);

-- ─────────────────────────────────────────
-- HOSTEL REQUESTS
-- ─────────────────────────────────────────
create table hostel_requests (
  id uuid default uuid_generate_v4() primary key,
  student_id uuid references profiles(id) on delete cascade,
  type text not null,
  description text,
  status text default 'pending' check (status in ('pending','approved','rejected')),
  created_at timestamptz default now()
);

-- ─────────────────────────────────────────
-- MESSAGES
-- ─────────────────────────────────────────
create table messages (
  id uuid default uuid_generate_v4() primary key,
  sender_id uuid references profiles(id) on delete cascade,
  receiver_id uuid references profiles(id),
  group_id uuid,
  content text not null,
  created_at timestamptz default now()
);

-- ─────────────────────────────────────────
-- GROUP PROJECTS
-- ─────────────────────────────────────────
create table group_projects (
  id uuid default uuid_generate_v4() primary key,
  name text not null,
  course_id uuid references courses(id),
  members uuid[],
  tasks jsonb,
  deadline timestamptz,
  created_at timestamptz default now()
);

-- ─────────────────────────────────────────
-- INTERNSHIPS
-- ─────────────────────────────────────────
create table internships (
  id uuid default uuid_generate_v4() primary key,
  title text not null,
  company text not null,
  description text,
  skills_required text[],
  location text,
  apply_url text,
  stipend text,
  duration text,
  scraped_at timestamptz default now()
);

-- ─────────────────────────────────────────
-- APPLICATIONS
-- ─────────────────────────────────────────
create table applications (
  id uuid default uuid_generate_v4() primary key,
  student_id uuid references profiles(id) on delete cascade,
  internship_id uuid references internships(id) on delete cascade,
  status text default 'applied' check (status in ('applied','shortlisted','rejected','accepted')),
  applied_at timestamptz default now()
);

-- ─────────────────────────────────────────
-- RESUMES
-- ─────────────────────────────────────────
create table resumes (
  id uuid default uuid_generate_v4() primary key,
  student_id uuid references profiles(id) on delete cascade,
  content jsonb,
  last_updated timestamptz default now()
);

-- ─────────────────────────────────────────
-- NOTES (with full text search)
-- ─────────────────────────────────────────
create table notes (
  id uuid default uuid_generate_v4() primary key,
  student_id uuid references profiles(id) on delete cascade,
  course_id uuid references courses(id),
  title text not null,
  content_text text,
  file_url text,
  file_type text,
  search_vector tsvector generated always as (
    to_tsvector('english', coalesce(title,'') || ' ' || coalesce(content_text,''))
  ) stored,
  created_at timestamptz default now()
);

-- Full text search index on notes
create index notes_search_idx on notes using gin(search_vector);

-- ─────────────────────────────────────────
-- CHAT SESSIONS
-- ─────────────────────────────────────────
create table chat_sessions (
  id uuid default uuid_generate_v4() primary key,
  student_id uuid references profiles(id) on delete cascade,
  title text default 'New chat',
  created_at timestamptz default now()
);

-- ─────────────────────────────────────────
-- CHAT MESSAGES
-- ─────────────────────────────────────────
create table chat_messages (
  id uuid default uuid_generate_v4() primary key,
  session_id uuid references chat_sessions(id) on delete cascade,
  role text check (role in ('user','assistant')),
  content text not null,
  sources jsonb,
  created_at timestamptz default now()
);

-- ─────────────────────────────────────────
-- STUDY PLANS
-- ─────────────────────────────────────────
create table study_plans (
  id uuid default uuid_generate_v4() primary key,
  student_id uuid references profiles(id) on delete cascade,
  week_start date not null,
  plan_json jsonb not null,
  generated_by_agent boolean default true,
  created_at timestamptz default now()
);

-- ─────────────────────────────────────────
-- MOOD LOGS
-- ─────────────────────────────────────────
create table mood_logs (
  id uuid default uuid_generate_v4() primary key,
  student_id uuid references profiles(id) on delete cascade,
  score integer check (score between 1 and 5),
  note text,
  logged_at timestamptz default now()
);

-- ─────────────────────────────────────────
-- SCREEN TIME
-- ─────────────────────────────────────────
create table screen_sessions (
  id uuid default uuid_generate_v4() primary key,
  student_id uuid references profiles(id) on delete cascade,
  date date default current_date,
  duration_mins integer default 0,
  updated_at timestamptz default now()
);

-- ─────────────────────────────────────────
-- REMINDERS
-- ─────────────────────────────────────────
create table reminders (
  id uuid default uuid_generate_v4() primary key,
  student_id uuid references profiles(id) on delete cascade,
  type text check (type in ('break','water','eyes','stress_check','fee','deadline')),
  message text not null,
  scheduled_at timestamptz,
  dismissed boolean default false,
  created_at timestamptz default now()
);

-- ─────────────────────────────────────────
-- AGENT LOGS (audit trail)
-- ─────────────────────────────────────────
create table agent_logs (
  id uuid default uuid_generate_v4() primary key,
  agent_name text not null,
  student_id uuid references profiles(id) on delete cascade,
  trigger text,
  action text,
  result jsonb,
  created_at timestamptz default now()
);

-- ─────────────────────────────────────────
-- NOTIFICATIONS
-- ─────────────────────────────────────────
create table notifications (
  id uuid default uuid_generate_v4() primary key,
  student_id uuid references profiles(id) on delete cascade,
  title text not null,
  message text not null,
  type text check (type in ('assignment','fee','agent','reminder','grade','internship')),
  read boolean default false,
  created_at timestamptz default now()
);

-- ─────────────────────────────────────────
-- SEED DATA — Courses
-- ─────────────────────────────────────────
insert into courses (id, name, code, schedule) values
  (uuid_generate_v4(), 'Operating Systems', 'CS301', '{"days":["Mon","Wed","Fri"],"time":"9:00 AM"}'),
  (uuid_generate_v4(), 'Database Management', 'CS302', '{"days":["Tue","Thu"],"time":"11:00 AM"}'),
  (uuid_generate_v4(), 'Machine Learning', 'CS401', '{"days":["Mon","Wed"],"time":"2:00 PM"}'),
  (uuid_generate_v4(), 'Computer Networks', 'CS303', '{"days":["Tue","Fri"],"time":"4:00 PM"}');

-- ─────────────────────────────────────────
-- SEED DATA — Internships
-- ─────────────────────────────────────────
insert into internships (title, company, description, skills_required, location, stipend, duration) values
  ('ML Engineer Intern', 'Google', 'Work on ML pipelines', ARRAY['Python','TensorFlow','ML'], 'Hyderabad', '₹50,000/month', '3 months'),
  ('Backend Developer Intern', 'Microsoft', 'Build REST APIs', ARRAY['Python','FastAPI','SQL'], 'Bangalore', '₹45,000/month', '6 months'),
  ('Data Science Intern', 'Amazon', 'Analyse large datasets', ARRAY['Python','Pandas','SQL','ML'], 'Remote', '₹40,000/month', '3 months'),
  ('Full Stack Intern', 'Flipkart', 'Build web features', ARRAY['React','Node.js','MongoDB'], 'Bangalore', '₹35,000/month', '6 months'),
  ('AI Research Intern', 'IBM', 'NLP model research', ARRAY['Python','NLP','PyTorch'], 'Hyderabad', '₹42,000/month', '4 months');
