export const formatCents = (cents: number): string => {
  return `$${(cents / 100).toFixed(2)}`;
};

export const formatCentsShort = (cents: number): string => {
  const dollars = cents / 100;
  if (dollars === Math.floor(dollars)) {
    return `$${dollars}`;
  }
  return `$${dollars.toFixed(2)}`;
};
