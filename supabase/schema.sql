-- Doctorat IA Expert v0.7.0
-- Execute this script in Supabase SQL Editor.
create table if not exists public.candidate_progress (
  user_id uuid primary key references auth.users(id) on delete cascade,
  payload jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now()
);
alter table public.candidate_progress enable row level security;
revoke all on public.candidate_progress from anon;
grant select, insert, update on public.candidate_progress to authenticated;
drop policy if exists "Users can read their own progress" on public.candidate_progress;
create policy "Users can read their own progress"
  on public.candidate_progress for select
  to authenticated using (auth.uid() = user_id);
drop policy if exists "Users can insert their own progress" on public.candidate_progress;
create policy "Users can insert their own progress"
  on public.candidate_progress for insert
  to authenticated with check (auth.uid() = user_id);
drop policy if exists "Users can update their own progress" on public.candidate_progress;
create policy "Users can update their own progress"
  on public.candidate_progress for update
  to authenticated using (auth.uid() = user_id) with check (auth.uid() = user_id);
