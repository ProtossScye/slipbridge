import { useCallback, useEffect, useState } from 'react';
import { RefreshControl, ScrollView, Text, View } from 'react-native';
import { getSummary, Summary } from './api';
import { money } from './money';
import { styles } from './styles';

export function Totals() {
  const [summary, setSummary] = useState<Summary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      setSummary(await getSummary());
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Could not load.');
    }
    setLoading(false);
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  return (
    <ScrollView refreshControl={<RefreshControl refreshing={loading} onRefresh={load} />}>
      {error ? <Text style={styles.error}>{error}</Text> : null}
      {summary?.currencies.map((c) => (
        <View key={c.currency} style={styles.card}>
          <Text style={styles.strong}>{c.currency}</Text>
          <Text>{c.won} won out of {c.settled} settled</Text>
          <Text>Staked {money(c.staked_minor, c.currency)}</Text>
          <Text>Returned {money(c.returned_minor, c.currency)}</Text>
          <Text style={styles.strong}>Net {money(c.net_minor, c.currency)}</Text>
        </View>
      ))}
      {summary && summary.needs_review > 0 && (
        <Text style={styles.empty}>{summary.needs_review} bet(s) need review and are not counted.</Text>
      )}
    </ScrollView>
  );
}
