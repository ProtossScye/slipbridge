create table public.bets (
    id            bigint generated always as identity primary key,
    user_id       uuid not null default auth.uid() references auth.users on delete cascade,
    sportsbook    text not null,
    external_id   text not null,
    display_ref   text,
    product       text not null,
    provenance    text not null check (provenance in ('file_import','account_link')),
    placed_at     timestamptz not null,
    currency      text not null,
    stake_minor   bigint not null check (stake_minor >= 0),
    payout_minor  bigint not null check (payout_minor >= 0),
    odds          numeric,
    status        text check (status in ('pending','won','lost','void')),
    review_reason text,
    imported_at   timestamptz not null default now(),
    unique (user_id, sportsbook, external_id)
);

create table public.bet_selections (
    bet_id      bigint not null references public.bets on delete cascade,
    position    int not null,
    odds        numeric,
    fixture_ref text,
    market_ref  text,
    outcome_ref text,
    sport       text,
    stat        text,
    line        numeric,
    side        text,
    primary key (bet_id, position)
);

alter table public.bets enable row level security;
alter table public.bet_selections enable row level security;

create policy own_bets on public.bets for all to authenticated
    using (user_id = (select auth.uid())) with check (user_id = (select auth.uid()));
create policy own_selections on public.bet_selections for all to authenticated
    using (exists (select 1 from public.bets b where b.id = bet_id and b.user_id = (select auth.uid())))
    with check (exists (select 1 from public.bets b where b.id = bet_id and b.user_id = (select auth.uid())));

revoke all on public.bets, public.bet_selections from anon, authenticated;
grant select, insert, update, delete on public.bets, public.bet_selections to authenticated;

-- One call = one transaction. Runs as the signed-in user, so the policies above still apply.
create function public.import_bets(p_sportsbook text, p_bets jsonb)
returns jsonb language plpgsql security invoker set search_path = '' as $$
declare
    b jsonb;
    v_id bigint;
    v_new boolean;
    added int := 0;
    updated int := 0;
    unchanged int := 0;
begin
    for b in select * from jsonb_array_elements(p_bets) loop
        v_id := null;
        insert into public.bets as t (sportsbook, provenance, external_id, display_ref, product,
            placed_at, currency, stake_minor, payout_minor, odds, status, review_reason)
        values (p_sportsbook, 'file_import', b->>'external_id', b->>'display_ref', b->>'product',
            (b->>'placed_at')::timestamptz, b->>'currency', (b->>'stake_minor')::bigint,
            (b->>'payout_minor')::bigint, (b->>'odds')::numeric, b->>'status', b->>'review_reason')
        on conflict (user_id, sportsbook, external_id) do update
            set status = excluded.status, review_reason = excluded.review_reason,
                payout_minor = excluded.payout_minor
            where (t.status, t.review_reason, t.payout_minor)
                is distinct from (excluded.status, excluded.review_reason, excluded.payout_minor)
        returning t.id, (t.xmax = 0) into v_id, v_new;

        if v_id is null then
            unchanged := unchanged + 1;
        elsif not v_new then
            updated := updated + 1;
        else
            added := added + 1;
            insert into public.bet_selections
            select v_id, l.position, l.odds, l.fixture_ref, l.market_ref, l.outcome_ref,
                   l.sport, l.stat, l.line, l.side
            from jsonb_to_recordset(b->'legs') as l(position int, odds numeric, fixture_ref text,
                market_ref text, outcome_ref text, sport text, stat text, line numeric, side text);
        end if;
    end loop;
    return jsonb_build_object('added', added, 'updated', updated, 'unchanged', unchanged);
end $$;

create function public.bet_summary()
returns jsonb language sql stable security invoker set search_path = '' as $$
    select jsonb_build_object(
        'currencies', coalesce((
            select jsonb_agg(to_jsonb(x) order by x.currency) from (
                select currency, count(*) as settled, count(*) filter (where status = 'won') as won,
                       sum(stake_minor) as staked_minor, sum(payout_minor) as returned_minor,
                       sum(payout_minor) - sum(stake_minor) as net_minor
                from public.bets where status in ('won','lost') group by currency) x), '[]'::jsonb),
        'needs_review', (select count(*) from public.bets where status is null))
$$;

revoke execute on function public.import_bets(text, jsonb), public.bet_summary() from public, anon;
grant execute on function public.import_bets(text, jsonb), public.bet_summary() to authenticated;
