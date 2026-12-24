// Amounts arrive as whole numbers of the smallest unit: kobo for NGN, 8 places for crypto.
export function money(minor: number, currency: string): string {
  const places = currency === 'NGN' ? 2 : 8;
  const digits = String(Math.abs(minor)).padStart(places + 1, '0');
  const whole = digits.slice(0, -places).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  let fraction = digits.slice(-places);
  if (currency !== 'NGN') fraction = fraction.replace(/0+$/, '');
  const sign = minor < 0 ? '−' : '';
  return `${sign}${whole}${fraction ? '.' + fraction : ''} ${currency}`;
}
