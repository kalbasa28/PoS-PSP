import type { Order } from '../api/generated';

export const calculateSubtotalFromOrder = (order: Order | null) => {
  if (order === null)
    return 0;

  return Number(order?.subtotal || 0)
};

export const calculateDiscountFromOrder = (order: Order | null) => {
  const discount = Number(order?.discount?.percentage ?? 0);
  return calculateSubtotalFromOrder(order) * (discount / 100);
};

export const calculateTaxFromOrder = (order: Order | null) => {
  let taxTotal = 0;
  for (const item of order?.orderItems || []) {
      taxTotal += Number(item.taxTotal || 0);
  }

  return taxTotal;
};

export const calculateTotalDueFromOrder = (order: Order | null) => {
  return Number(order?.totalDue || 0);
}

export const calculateTotalPaidFromOrder = (order: Order | null) => {
  return Number(order?.totalPaid || 0);
}

export const calculateTotalFromOrder = (order: Order | null) => {
    return calculateTotalDueFromOrder(order) - calculateTotalPaidFromOrder(order);
};
