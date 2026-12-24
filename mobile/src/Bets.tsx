import { useCallback, useEffect, useState } from 'react';
import { FlatList, RefreshControl, Text, View } from 'react-native';
import { Bet, getBets, PAGE_SIZE } from './api';
import { money } from './money';
import { styles } from './styles';

const STATUS = {
  won: { label: 'Won', color: '#127a3d' },
  lost: { label: 'Lost', color: '#b3261e' },
  void: { label: 'Void', color: '#555' },
  pending: { label: 'Pending', color: '#8a5a00' },
  review: { label: 'Needs review', color: '#8a5a00' },
};

function Row({ bet }: { bet: Bet }) {
  const status = STATUS[bet.status ?? 'review'];
  const legs = bet.selections.length;
  return (
    <View style={styles.card}>
      <View style={styles.line}>
        <Text style={styles.strong}>
          {bet.product === 'swish' ? 'Player props' : 'Sportsbook'} · {legs} {legs === 1 ? 'leg' : 'legs'}
        </Text>
        <Text style={[styles.strong, { color: status.color }]}>{status.label}</Text>
      </View>
      <View style={styles.line}>
        <Text>Stake {money(bet.stake_minor, bet.currency)}</Text>
        <Text>{bet.odds ? `Odds ${bet.odds}` : ''}</Text>
      </View>
      {bet.status !== 'lost' && <Text>Returned {money(bet.payout_minor, bet.currency)}</Text>}
      {bet.review_reason && <Text style={styles.muted}>{bet.review_reason}</Text>}
      <Text style={styles.muted}>
        {new Date(bet.placed_at).toLocaleString()} · {bet.display_ref}
      </Text>
    </View>
  );
}

export function Bets() {
  const [bets, setBets] = useState<Bet[]>([]);
  const [more, setMore] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = useCallback(async (offset: number) => {
    setLoading(true);
    setError('');
    try {
      const page = await getBets(offset);
      setBets((old) => (offset ? [...old, ...page] : page));
      setMore(page.length === PAGE_SIZE);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Could not load.');
    }
    setLoading(false);
  }, []);

  useEffect(() => {
    load(0);
  }, [load]);

  return (
    <FlatList
      data={bets}
      keyExtractor={(bet) => String(bet.id)}
      renderItem={({ item }) => <Row bet={item} />}
      refreshControl={<RefreshControl refreshing={loading} onRefresh={() => load(0)} />}
      onEndReached={() => more && !loading && !error && load(bets.length)}
      ListHeaderComponent={error ? <Text style={styles.error}>{error}</Text> : undefined}
      ListEmptyComponent={loading || error ? undefined : <Text style={styles.empty}>No bets yet.</Text>}
    />
  );
}
