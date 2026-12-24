import { useState } from 'react';
import { Pressable, Text, TextInput, View } from 'react-native';
import { supabase } from './supabase';
import { styles } from './styles';

export function SignIn() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState(false);

  async function run(create: boolean) {
    setBusy(true);
    setMessage('');
    const credentials = { email: email.trim(), password };
    const { error } = create
      ? await supabase.auth.signUp(credentials)
      : await supabase.auth.signInWithPassword(credentials);
    if (error) setMessage(error.message);
    else if (create) setMessage('Check your email, tap the link, then sign in here.');
    setBusy(false);
  }

  return (
    <View style={styles.signIn}>
      <Text style={styles.title}>Slipbridge</Text>
      <TextInput style={styles.input} placeholder="Email" value={email} onChangeText={setEmail}
        autoCapitalize="none" autoComplete="email" keyboardType="email-address" />
      <TextInput style={styles.input} placeholder="Slipbridge password (not your Stake one)"
        value={password} onChangeText={setPassword} secureTextEntry autoCapitalize="none" />
      <Pressable style={styles.button} disabled={busy} onPress={() => run(false)}>
        <Text style={styles.buttonText}>{busy ? 'Please wait…' : 'Sign in'}</Text>
      </Pressable>
      <Pressable disabled={busy} onPress={() => run(true)}>
        <Text style={styles.link}>Create account</Text>
      </Pressable>
      <Text style={styles.muted}>{message}</Text>
    </View>
  );
}
