begin;

create schema if not exists extensions;
create extension if not exists vector with schema extensions;
set local search_path = public, extensions;
grant usage on schema extensions to service_role;

create table if not exists public.jurista_faq_cache (
    slug text primary key,
    catalog_version integer not null,
    question text not null,
    answer text not null,
    sources jsonb not null check (jsonb_typeof(sources) = 'array'),
    embedding_model text not null,
    embedding vector(768) not null,
    expires_at timestamptz not null
);

alter table public.jurista_faq_cache enable row level security;
revoke all on public.jurista_faq_cache from public, anon, authenticated;
grant select, insert, update, delete on public.jurista_faq_cache to service_role;

create or replace function public.jurista_lookup_faq(
    faq_slug text,
    faq_version integer,
    model_name text,
    query_embedding vector(768) default null,
    min_similarity double precision default null
)
returns table (answer text, sources jsonb, similarity double precision)
language sql stable security invoker
set search_path = public, extensions
as $$
    select faq.answer, faq.sources, 1 - (faq.embedding <=> query_embedding)
    from public.jurista_faq_cache as faq
    where faq.slug = faq_slug
      and faq.catalog_version = faq_version
      and faq.embedding_model = model_name
      and faq.expires_at > now()
      and (
          query_embedding is null
          or 1 - (faq.embedding <=> query_embedding) >= min_similarity
      )
$$;

revoke all on function public.jurista_lookup_faq(
    text, integer, text, vector, double precision
) from public, anon, authenticated;
grant execute on function public.jurista_lookup_faq(
    text, integer, text, vector, double precision
) to service_role;

commit;
