-- Smart Visitor Access System
-- Run this whole file in Supabase Dashboard -> SQL Editor.
-- One database, two application tables. Supabase Auth stores login credentials.

create extension if not exists pgcrypto;

-- Resident profile: the id is the same UUID as the Supabase Auth user.
create table if not exists public.profiles (
    id uuid primary key references auth.users(id) on delete cascade,
    full_name text not null,
    role text not null default 'resident'
        check (role in ('resident', 'security', 'admin')),
    created_at timestamptz not null default now()
);

-- Visitor passes. The raw QR token is NEVER stored in the database.
create table if not exists public.visitor_passes (
    id uuid primary key default gen_random_uuid(),
    resident_id uuid not null references public.profiles(id) on delete cascade,
    visitor_name text not null,
    visit_date date not null,
    valid_from timestamptz not null,
    valid_until timestamptz not null,
    token_hash text not null unique,
    status text not null default 'approved'
        check (status in ('approved', 'revoked')),
    used_at timestamptz,
    created_at timestamptz not null default now(),
    constraint valid_visit_window check (valid_until > valid_from),
    constraint visitor_name_not_blank check (length(trim(visitor_name)) > 0)
);

create index if not exists visitor_passes_resident_id_idx
    on public.visitor_passes(resident_id);
create index if not exists visitor_passes_token_hash_idx
    on public.visitor_passes(token_hash);

-- Automatically create a profile when a user signs up through Supabase Auth.
create or replace function public.handle_new_user()
returns trigger
language plpgsql
security definer
set search_path = ''
as $$
begin
    insert into public.profiles (id, full_name)
    values (
        new.id,
        coalesce(new.raw_user_meta_data ->> 'full_name', 'New resident')
    );
    return new;
end;
$$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created
after insert on auth.users
for each row execute procedure public.handle_new_user();

-- Enable row-level security.
alter table public.profiles enable row level security;
alter table public.visitor_passes enable row level security;

-- Residents can read only their own profile.
drop policy if exists "Residents read own profile" on public.profiles;
create policy "Residents read own profile"
on public.profiles for select
to authenticated
using (id = (select auth.uid()));

-- Residents can read only their own visitor passes.
drop policy if exists "Residents read own passes" on public.visitor_passes;
create policy "Residents read own passes"
on public.visitor_passes for select
to authenticated
using (resident_id = (select auth.uid()));

-- Residents cannot directly insert/update visitor passes from the browser.
-- Pass creation and revocation will go through the trusted Flask backend,
-- which checks the signed-in user's identity before making changes.

-- Atomically consume a pass once. Called only by the trusted backend/service role.
create or replace function public.consume_visitor_pass(p_token_hash text)
returns table (
    outcome text,
    visitor_name text,
    resident_id uuid
)
language plpgsql
security definer
set search_path = ''
as $$
declare
    v_pass public.visitor_passes%rowtype;
begin
    select *
      into v_pass
      from public.visitor_passes
     where token_hash = p_token_hash
     for update;

    if not found then
        return query select 'invalid'::text, null::text, null::uuid;
        return;
    end if;

    if v_pass.status <> 'approved' then
        return query select 'revoked'::text, v_pass.visitor_name, v_pass.resident_id;
        return;
    end if;

    if now() < v_pass.valid_from or now() > v_pass.valid_until then
        return query select 'expired_or_not_yet_valid'::text, v_pass.visitor_name, v_pass.resident_id;
        return;
    end if;

    if v_pass.used_at is not null then
        return query select 'already_used'::text, v_pass.visitor_name, v_pass.resident_id;
        return;
    end if;

    update public.visitor_passes
       set used_at = now()
     where id = v_pass.id;

    return query select 'approved'::text, v_pass.visitor_name, v_pass.resident_id;
end;
$$;

-- Do not grant this function to normal website users.
revoke all on function public.consume_visitor_pass(text) from public, anon, authenticated;
grant execute on function public.consume_visitor_pass(text) to service_role;

-- Important:
-- The Flask backend uses the Supabase service-role key. It must verify the
-- resident's Supabase access token before creating/revoking passes.
-- Never expose that service-role key in website files.
