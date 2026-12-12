-- Doctorat IA Expert v1.6.0
-- Migration additive : limite les recherches à 5 par utilisateur et par jour.
-- Exécuter dans Supabase SQL Editor avant de déployer la fonction Edge.

create table if not exists public.doctoral_search_usage (
  user_id uuid not null references auth.users(id) on delete cascade,
  usage_date date not null default (now() at time zone 'utc')::date,
  searches integer not null default 0 check (searches >= 0 and searches <= 5),
  primary key (user_id, usage_date)
);

alter table public.doctoral_search_usage enable row level security;
revoke all on public.doctoral_search_usage from anon, authenticated;
grant all on public.doctoral_search_usage to service_role;

create or replace function public.consume_doctoral_search_quota(p_user_id uuid)
returns boolean
language plpgsql
security definer
set search_path = public
as $$
declare
  v_searches integer;
begin
  insert into public.doctoral_search_usage(user_id, usage_date, searches)
  values (p_user_id, (now() at time zone 'utc')::date, 1)
  on conflict (user_id, usage_date)
  do update set searches = public.doctoral_search_usage.searches + 1
  where public.doctoral_search_usage.searches < 5
  returning searches into v_searches;

  return found;
end;
$$;

revoke all on function public.consume_doctoral_search_quota(uuid) from public, anon, authenticated;
grant execute on function public.consume_doctoral_search_quota(uuid) to service_role;
