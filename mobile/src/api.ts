import { API_URL } from './config';
import { supabase } from './supabase';

export type Bet = {
  id: number;
  display_ref: string | null;
  product: string;
  placed_at: string;
  currency: string;
  stake_minor: number;
  payout_minor: number;
  odds: string | null;
  status: 'pending' | 'won' | 'lost' | 'void' | null;
  review_reason: string | null;
  selections: { position: number }[];
};

export type Summary = {
  currencies: {
    currency: string;
    settled: number;
    won: number;
    staked_minor: number;
    returned_minor: number;
    net_minor: number;
  }[];
  needs_review: number;
};

async function get<T>(path: string): Promise<T> {
  const { data } = await supabase.auth.getSession();
  if (!data.session) throw new Error('Sign in again.');
  const response = await fetch(API_URL + path, {
    headers: { Authorization: `Bearer ${data.session.access_token}` },
  });
  if (!response.ok) throw new Error(`Could not load (${response.status}). Pull down to try again.`);
  return response.json();
}

export const PAGE_SIZE = 50;
export const getBets = (offset: number) => get<Bet[]>(`/v1/bets?limit=${PAGE_SIZE}&offset=${offset}`);
export const getSummary = () => get<Summary>('/v1/summary');
