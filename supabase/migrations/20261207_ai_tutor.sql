-- v1.5.0: additive daily quota for the optional external AI tutor.
-- This migration does not alter or delete candidate accounts, progress, history,
-- suggestions, or any existing table.
create table if not exists public.ai_tutor_usage (
  user_id uuid not null references auth.users(id) on delete cascade,
  usage_date date not null default current_date,
  request_count integer not null default 0 check (request_count >= 0),
  primary key (user_id, usage_date)
);

alter table public.ai_tutor_usage enable row level security;
revoke all on public.ai_tutor_usage from anon, authenticated;
grant all on public.ai_tutor_usage to service_role;

create or replace function public.consume_ai_tutor_quota(
  p_user_id uuid,
  p_daily_limit integer default 15
)
returns boolean
language plpgsql
security definer
set search_path = public
as $$
declare
  current_count integer;
begin
  if p_user_id is null or p_daily_limit < 1 then
    return false;
  end if;

  insert into public.ai_tutor_usage (user_id, usage_date, request_count)
  values (p_user_id, current_date, 1)
  on conflict (user_id, usage_date)
  do update set request_count = public.ai_tutor_usage.request_count + 1
  returning request_count into current_count;

  return current_count <= p_daily_limit;
end;
$$;

revoke all on function public.consume_ai_tutor_quota(uuid, integer) from public, anon, authenticated;
grant execute on function public.consume_ai_tutor_quota(uuid, integer) to service_role;

notify pgrst, 'reload schema';
