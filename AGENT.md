Nightly reconciliation between our payments and the payment processor's
settlement file.

Rules (from the finance team):

1. A payment is settled when the processor's file has a line with the same
   payment id AND the same amount. A line with the same id but a different
   amount is a mismatch: the payment is still unsettled.
2. The merchant fee is amount x rate / 100, in whole cents, rounded half up (0.5
   cent goes up). Rates come from the merchant contract as text, for example
   "2.9".
