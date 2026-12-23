-- Margin accounts: tables and rules. Paste into the Supabase SQL editor and run once.
-- Students can read and change only their own rows. The owner can read everyone's. Nobody else can read anything.

create table public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  name text not null check (char_length(name) between 1 and 24),
  age_ok boolean not null check (age_ok),            -- "I'm 13 or older"
  created_at timestamptz not null default now()
);
create table public.attempts (
  user_id uuid not null references auth.users(id) on delete cascade,
  id text not null check (char_length(id) <= 60),
  test text not null check (char_length(test) <= 40),
  kind text not null check (char_length(kind) <= 20),
  taken_at timestamptz not null,
  total int check (total between 400 and 1600),
  rw int check (rw between 200 and 800),
  math int check (math between 200 and 800),
  data jsonb not null check (pg_column_size(data) < 200000),
  primary key (user_id, id)
);
create table public.progress (
  user_id uuid primary key references auth.users(id) on delete cascade,
  skills jsonb not null default '{}',
  answered int not null default 0,
  state jsonb not null default '{}' check (pg_column_size(state) < 1000000),
  updated_at timestamptz not null default now()
);
create table public.owners (user_id uuid primary key references auth.users(id) on delete cascade);

create function public.is_owner() returns boolean language sql stable security definer set search_path = '' as
$$ select exists (select 1 from public.owners where user_id = auth.uid()) $$;
create function public.delete_me() returns void language sql security definer set search_path = '' as
$$ delete from auth.users where id = auth.uid() $$;
revoke all on function public.is_owner(), public.delete_me() from public, anon;
grant execute on function public.is_owner(), public.delete_me() to authenticated;

alter table public.profiles enable row level security;
alter table public.attempts enable row level security;
alter table public.progress enable row level security;
alter table public.owners   enable row level security;   -- no rules on purpose: only you, in the dashboard, can edit it

create policy "read own or owner" on public.profiles for select to authenticated using (id = (select auth.uid()) or (select public.is_owner()));
create policy "add own"           on public.profiles for insert to authenticated with check (id = (select auth.uid()));
create policy "change own"        on public.profiles for update to authenticated using (id = (select auth.uid())) with check (id = (select auth.uid()));
create policy "read own or owner" on public.attempts for select to authenticated using (user_id = (select auth.uid()) or (select public.is_owner()));
create policy "add own"           on public.attempts for insert to authenticated with check (user_id = (select auth.uid()));
create policy "change own"        on public.attempts for update to authenticated using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));
create policy "read own or owner" on public.progress for select to authenticated using (user_id = (select auth.uid()) or (select public.is_owner()));
create policy "add own"           on public.progress for insert to authenticated with check (user_id = (select auth.uid()));
create policy "change own"        on public.progress for update to authenticated using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));

revoke all on public.profiles, public.attempts, public.progress, public.owners from anon;
grant select, insert, update on public.profiles, public.attempts, public.progress to authenticated;

-- After you make your own account on Margin, run this once with your email:
-- insert into public.owners select id from auth.users where email = 'YOUR EMAIL';
