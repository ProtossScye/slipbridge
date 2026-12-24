import { Session } from '@supabase/supabase-js';
import { StatusBar } from 'expo-status-bar';
import { useEffect, useState } from 'react';
import { Pressable, Text, View } from 'react-native';
import { SafeAreaProvider, SafeAreaView } from 'react-native-safe-area-context';
import { Bets } from './src/Bets';
import { SignIn } from './src/SignIn';
import { supabase } from './src/supabase';
import { styles } from './src/styles';
import { Totals } from './src/Totals';

export default function App() {
  const [session, setSession] = useState<Session | null>(null);
  const [tab, setTab] = useState<'bets' | 'totals'>('bets');

  useEffect(() => {
    supabase.auth.getSession().then(({ data }) => setSession(data.session));
    const { data } = supabase.auth.onAuthStateChange((_event, next) => setSession(next));
    return () => data.subscription.unsubscribe();
  }, []);

  return (
    <SafeAreaProvider>
      <SafeAreaView style={styles.screen}>
        <StatusBar style="dark" />
        {!session ? (
          <SignIn />
        ) : (
          <>
            <View style={styles.header}>
              <Pressable onPress={() => setTab('bets')}>
                <Text style={[styles.tab, tab === 'bets' && styles.tabOn]}>My bets</Text>
              </Pressable>
              <Pressable onPress={() => setTab('totals')}>
                <Text style={[styles.tab, tab === 'totals' && styles.tabOn]}>Summary</Text>
              </Pressable>
              <Pressable style={styles.signOut} onPress={() => supabase.auth.signOut()}>
                <Text>Sign out</Text>
              </Pressable>
            </View>
            {/* The key clears one user's data from the screen before another signs in. */}
            {tab === 'bets' ? <Bets key={session.user.id} /> : <Totals key={session.user.id} />}
          </>
        )}
      </SafeAreaView>
    </SafeAreaProvider>
  );
}
