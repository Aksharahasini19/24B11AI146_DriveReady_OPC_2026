# Owner approval checkpoints — preparation for Day 07

Day 06 is deliberately **read-only**. The `order` branch can validate and **preview** an unsaved fictional request; it cannot save to Google Sheets, confirm a booking, collect a payment, or order real products.

A future human/owner approval checkpoint should be mandatory before any of these actions:

1. Saving a requested garment alteration or bespoke stitching draft to a business system.
2. Committing to a production slot or pickup/fulfilment date.
3. Confirming an item is physically in stock or promising delivery.
4. Quoting custom tailoring prices, discounts, or cancellation/refund exceptions.
5. Sharing personal details across customer threads or forwarding a request to a third party.
6. Charging a payment method, issuing a paid receipt, or communicating a real order confirmation.

**Safe design:** validate a draft -> show the exact record -> ask the human owner/customer for approval -> verify authorization in code -> write once -> log the actual success/failure. Never rely on an LLM statement such as “approved” as permission.

This project contains only invented customer names and a synthetic catalogue. Day 07 will implement the approval pattern separately.
