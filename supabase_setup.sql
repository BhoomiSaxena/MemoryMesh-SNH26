create table if not exists public.memorymesh_workspaces (
 id text primary key check (id ~ '^[a-f0-9]{64}$'),
 revision bigint not null default 0 check (revision >= 0),
 state jsonb not null check (jsonb_typeof(state) = 'object')
);
alter table public.memorymesh_workspaces enable row level security;
revoke all on public.memorymesh_workspaces from anon, authenticated, public;
grant select, insert, update on public.memorymesh_workspaces to service_role;
