begin;

create table public.jurista_chat_threads (
    id uuid primary key default gen_random_uuid(),
    owner_id uuid not null references auth.users(id) on delete cascade,
    title text not null default 'New Chat' check (length(btrim(title)) between 1 and 120),
    revision integer not null default 0 check (revision >= 0),
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create index jurista_chat_threads_owner_updated
    on public.jurista_chat_threads (owner_id, updated_at desc, id);

create table public.jurista_chat_messages (
    id bigint generated always as identity primary key,
    thread_id uuid not null references public.jurista_chat_threads(id) on delete cascade,
    turn_id uuid not null,
    role text not null check (role in ('user', 'assistant')),
    content text not null check (length(btrim(content)) > 0),
    metadata jsonb not null default '{}' check (jsonb_typeof(metadata) = 'object'),
    created_at timestamptz not null default now(),
    unique (thread_id, turn_id, role)
);

create index jurista_chat_messages_thread_order
    on public.jurista_chat_messages (thread_id, id);

alter table public.jurista_chat_threads enable row level security;
alter table public.jurista_chat_messages enable row level security;
revoke all on public.jurista_chat_threads, public.jurista_chat_messages from public, anon, authenticated;
grant select, delete on public.jurista_chat_threads to authenticated;
grant insert (owner_id, title), update (title) on public.jurista_chat_threads to authenticated;
grant select on public.jurista_chat_messages to authenticated;
grant select, update on public.jurista_chat_threads to service_role;
grant select, insert on public.jurista_chat_messages to service_role;
grant usage on sequence public.jurista_chat_messages_id_seq to service_role;

create policy "Owners can read and manage their threads"
on public.jurista_chat_threads for all to authenticated
using (owner_id = (select auth.uid()))
with check (owner_id = (select auth.uid()));

create policy "Owners can read messages in their threads"
on public.jurista_chat_messages for select to authenticated
using (exists (
    select 1 from public.jurista_chat_threads as thread
    where thread.id = thread_id and thread.owner_id = (select auth.uid())
));

create function public.jurista_get_chat_context(
    target_thread uuid, requested_turn uuid, history_limit integer
) returns jsonb
language sql stable security invoker
set search_path = ''
as $$
    select jsonb_build_object(
        'owner_id', thread.owner_id,
        'revision', thread.revision,
        'existing_question', (
            select content from public.jurista_chat_messages
            where thread_id = thread.id and turn_id = requested_turn and role = 'user'
        ),
        'existing_reply', (
            select to_jsonb(reply) from public.jurista_chat_messages as reply
            where thread_id = thread.id and turn_id = requested_turn and role = 'assistant'
        ),
        'history', coalesce((
            select jsonb_agg(jsonb_build_object('role', recent.role, 'content', recent.content)
                             order by recent.id)
            from (
                select id, role, content from public.jurista_chat_messages
                where thread_id = thread.id
                order by id desc limit least(greatest(history_limit, 2), 40)
            ) as recent
        ), '[]'::jsonb)
    )
    from public.jurista_chat_threads as thread
    where thread.id = target_thread and thread.owner_id = (select auth.uid())
$$;

-- Only the server may write authoritative assistant messages. It obtains
-- verified_owner from the RLS-protected context call for this same turn.
create function public.jurista_save_chat_turn(
    target_thread uuid, verified_owner uuid, requested_turn uuid, expected_revision integer,
    question text, answer text, answer_metadata jsonb, suggested_title text
) returns jsonb
language plpgsql security invoker
set search_path = ''
as $$
declare
    current_revision integer;
    reply public.jurista_chat_messages%rowtype;
begin
    select revision into current_revision
    from public.jurista_chat_threads
    where id = target_thread and owner_id = verified_owner
    for update;
    if not found then
        raise sqlstate 'PT404' using message = 'Chat not found';
    end if;

    select * into reply from public.jurista_chat_messages
    where thread_id = target_thread and turn_id = requested_turn and role = 'assistant';
    if found then
        if not exists (
            select 1 from public.jurista_chat_messages where thread_id = target_thread
            and turn_id = requested_turn and role = 'user' and content = question
        ) then
            raise sqlstate 'PT409' using message = 'Turn identifier was already used';
        end if;
        return to_jsonb(reply);
    end if;
    if current_revision <> expected_revision then
        raise sqlstate 'PT409' using message = 'Chat changed on another device';
    end if;

    insert into public.jurista_chat_messages (thread_id, turn_id, role, content)
    values (target_thread, requested_turn, 'user', question);
    insert into public.jurista_chat_messages (thread_id, turn_id, role, content, metadata)
    values (target_thread, requested_turn, 'assistant', answer, answer_metadata)
    returning * into reply;

    update public.jurista_chat_threads
    set revision = revision + 1, updated_at = now(),
        title = case when revision = 0 and title = 'New Chat' then suggested_title else title end
    where id = target_thread;

    return to_jsonb(reply);
end
$$;

revoke all on function public.jurista_get_chat_context(uuid, uuid, integer)
    from public, anon, authenticated;
grant execute on function public.jurista_get_chat_context(uuid, uuid, integer) to authenticated;
revoke all on function public.jurista_save_chat_turn(uuid, uuid, uuid, integer, text, text, jsonb, text)
    from public, anon, authenticated;
grant execute on function public.jurista_save_chat_turn(uuid, uuid, uuid, integer, text, text, jsonb, text)
    to service_role;

notify pgrst, 'reload schema';
commit;
