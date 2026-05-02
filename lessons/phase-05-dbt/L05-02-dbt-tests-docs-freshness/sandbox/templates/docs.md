{% docs orders_status %}
Order lifecycle status.

- `pending`: order created, charge not captured yet
- `paid`: charge succeeded, money in our account
- `cancelled`: customer or fraud-prevention cancelled before capture
- `refunded`: full refund issued after capture

Source of truth: Stripe `charge.status` field.
{% enddocs %}

{% docs customer_country %}
ISO-3166 alpha-2 country code derived from billing address.

`UNKNOWN` indicates address could not be resolved at order time.
{% enddocs %}
