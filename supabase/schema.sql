-- Doctorat IA Expert v0.9.0
-- Execute this script in Supabase SQL Editor.
-- Table des progressions candidates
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

-- Liste d'autorisation des administrateurs.
-- Aucun candidat ne peut s'attribuer ce rôle depuis l'application.
create table if not exists public.admin_users (
  user_id uuid primary key references auth.users(id) on delete cascade,
  created_at timestamptz not null default now()
);
alter table public.admin_users enable row level security;
revoke all on public.admin_users from anon;
revoke all on public.admin_users from authenticated;
grant select on public.admin_users to authenticated;

drop policy if exists "Admins can read their own role" on public.admin_users;
create policy "Admins can read their own role"
  on public.admin_users for select
  to authenticated using (auth.uid() = user_id);

-- Un administrateur peut consulter les progressions de tous les candidats.
-- La politique personnelle ci-dessus reste active pour les candidats.
drop policy if exists "Admins can read all candidate progress" on public.candidate_progress;
create policy "Admins can read all candidate progress"
  on public.candidate_progress for select
  to authenticated
  using (
    exists (
      select 1 from public.admin_users a
      where a.user_id = auth.uid()
    )
  );

-- Rafraîchir le cache API après création/modification des tables.
notify pgrst, 'reload schema';


-- Boîte à idées : envoi public, consultation réservée aux administrateurs.
create table if not exists public.suggestion_box (
  id bigint generated always as identity primary key,
  suggestion varchar(30) not null check (char_length(btrim(suggestion)) between 1 and 30),
  created_at timestamptz not null default now()
);
alter table public.suggestion_box enable row level security;
revoke all on public.suggestion_box from anon, authenticated;
grant insert on public.suggestion_box to anon, authenticated;
grant select on public.suggestion_box to authenticated;

drop policy if exists "Anyone can submit an idea" on public.suggestion_box;
create policy "Anyone can submit an idea"
  on public.suggestion_box for insert
  to anon, authenticated
  with check (char_length(btrim(suggestion)) between 1 and 30);

drop policy if exists "Only admins can read ideas" on public.suggestion_box;
create policy "Only admins can read ideas"
  on public.suggestion_box for select
  to authenticated
  using (
    exists (
      select 1 from public.admin_users a
      where a.user_id = auth.uid()
    )
  );

notify pgrst, 'reload schema';
