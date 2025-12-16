// utils/orderCalculations.ts
import type { Order } from '../api/generated';

export const calculateSubtotalFromOrder = (order: Order | null) => {
  if (!order?.orderItems) return 0;
  return order.orderItems.reduce(
    (sum, i) => sum + Number(i.unitPrice ?? 0) * i.quantity,
    0
  );
};

export const calculateDiscountFromOrder = (order: Order | null) => {
  const subtotal = calculateSubtotalFromOrder(order);
  const discount = Number(order?.discount ?? 0);
  return subtotal * (discount / 100);
};

// Could possibly get from the Database the tax rate
// for now ts is hardcoded
export const calculateTaxFromOrder = (order: Order | null) => {
  const taxable = calculateSubtotalFromOrder(order) - calculateDiscountFromOrder(order);
  return taxable * 0.15;
};

export const calculateTotalFromOrder = (order: Order | null) => {
  return (
    calculateSubtotalFromOrder(order) -
    calculateDiscountFromOrder(order) +
    calculateTaxFromOrder(order)
  );
};
