begin;

set local search_path = public, extensions;

create table if not exists public.landmark_precedents (
    slug text primary key check (slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$'),
    case_name text not null check (btrim(case_name) <> ''),
    citation text not null unique check (btrim(citation) <> ''),
    court text not null default 'Supreme Court of India',
    year integer not null check (year >= 1950),
    legal_doctrine text not null check (btrim(legal_doctrine) <> ''),
    key_holding text not null check (btrim(key_holding) <> ''),
    judgment_url text not null unique check (judgment_url ~ '^https://[^[:space:]]+$'),
    embedding_model text,
    embedding vector(768),
    check (
        (embedding is null and embedding_model is null)
        or (embedding is not null and embedding_model is not null and vector_norm(embedding) > 0)
    ),
    search_document tsvector generated always as (
        setweight(to_tsvector('english', case_name || ' ' || citation), 'A')
        || setweight(to_tsvector('english', legal_doctrine), 'B')
        || setweight(to_tsvector('english', key_holding), 'C')
    ) stored
);

create index if not exists landmark_precedents_search_idx
    on public.landmark_precedents using gin (search_document);

alter table public.landmark_precedents enable row level security;
revoke all on public.landmark_precedents from public, anon, authenticated;
grant select, insert, update on public.landmark_precedents to service_role;

create or replace function public.match_landmark_precedents(
    search_text text,
    match_count integer default 3,
    query_embedding vector(768) default null,
    model_name text default null,
    min_similarity double precision default null
)
returns table (
    slug text, case_name text, citation text, court text, year integer,
    legal_doctrine text, key_holding text, judgment_url text, similarity double precision
)
language sql stable security invoker
set search_path = public, extensions
as $$
    with query as (
        select plainto_tsquery('english', search_text) as keywords,
               btrim(regexp_replace(lower(search_text), '[^[:alnum:]]+', ' ', 'g')) as normalized
    ), lexical as (
        select p.slug,
               case
                   when query.normalized in (
                       btrim(regexp_replace(lower(p.citation), '[^[:alnum:]]+', ' ', 'g')),
                       btrim(regexp_replace(lower(p.case_name), '[^[:alnum:]]+', ' ', 'g'))
                   ) then 2
                   else 1
               end as priority,
               ts_rank_cd(p.search_document, query.keywords) as rank,
               null::double precision as similarity
        from public.landmark_precedents p
        cross join query
        where p.search_document @@ query.keywords
           or query.normalized = btrim(regexp_replace(lower(p.citation), '[^[:alnum:]]+', ' ', 'g'))
    ), semantic as (
        select p.slug, 0 as priority, 0::real as rank,
               1 - (p.embedding <=> query_embedding) as similarity
        from public.landmark_precedents p
        where query_embedding is not null
          and min_similarity > 0 and min_similarity <= 1
          and p.embedding_model = model_name
          and 1 - (p.embedding <=> query_embedding) >= min_similarity
          and not exists (select from lexical where lexical.slug = p.slug)
    ), matches as (
        select * from lexical
        union all
        select * from semantic
    )
    select p.slug, p.case_name, p.citation, p.court, p.year, p.legal_doctrine,
           p.key_holding, p.judgment_url, matches.similarity
    from matches
    join public.landmark_precedents p on p.slug = matches.slug
    order by matches.priority desc, matches.rank desc, matches.similarity desc nulls last, p.slug
    limit greatest(0, least(coalesce(match_count, 3), 10))
$$;

revoke all on function public.match_landmark_precedents(
    text, integer, vector, text, double precision
) from public, anon, authenticated;
grant execute on function public.match_landmark_precedents(
    text, integer, vector, text, double precision
) to service_role;

commit;
