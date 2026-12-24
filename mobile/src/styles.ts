import { StyleSheet } from 'react-native';

export const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: '#fff' },
  signIn: { flex: 1, justifyContent: 'center', padding: 24, gap: 12 },
  title: { fontSize: 28, fontWeight: '700' },
  input: { borderWidth: 1, borderColor: '#bbb', borderRadius: 8, padding: 12, fontSize: 16, color: '#000' },
  button: { backgroundColor: '#111', borderRadius: 8, padding: 14, alignItems: 'center' },
  buttonText: { color: '#fff', fontWeight: '600', fontSize: 16 },
  link: { textAlign: 'center', padding: 8, textDecorationLine: 'underline' },
  card: { marginHorizontal: 16, marginTop: 12, padding: 14, borderWidth: 1, borderColor: '#ddd', borderRadius: 10, gap: 4 },
  line: { flexDirection: 'row', justifyContent: 'space-between', gap: 8 },
  strong: { fontWeight: '700', fontSize: 16 },
  muted: { color: '#666', fontSize: 13 },
  error: { color: '#b3261e', padding: 16 },
  empty: { textAlign: 'center', padding: 24, color: '#666' },
  header: { flexDirection: 'row', alignItems: 'center', paddingHorizontal: 16, paddingVertical: 8, gap: 20 },
  tab: { fontSize: 18, color: '#888' },
  tabOn: { color: '#000', fontWeight: '700' },
  signOut: { marginLeft: 'auto' },
});
