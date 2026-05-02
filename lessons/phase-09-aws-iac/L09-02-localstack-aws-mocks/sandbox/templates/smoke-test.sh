#!/usr/bin/env bash
# L09-02 — smoke test против LocalStack.
set -euo pipefail

PROFILE="${PROFILE:-localstack}"
BUCKET="retail360-smoke-$(date +%s)"

echo "== health =="
curl -s http://localhost:4566/_localstack/health | python3 -m json.tool | head -20

echo
echo "== create bucket s3://$BUCKET =="
aws s3 mb "s3://$BUCKET" --profile "$PROFILE"

echo
echo "== upload =="
echo "hello from L09-02 $(date)" > /tmp/retail360-smoke.txt
aws s3 cp /tmp/retail360-smoke.txt "s3://$BUCKET/test.txt" --profile "$PROFILE"

echo
echo "== list =="
aws s3 ls "s3://$BUCKET/" --profile "$PROFILE"

echo
echo "== download =="
aws s3 cp "s3://$BUCKET/test.txt" /tmp/retail360-smoke-out.txt --profile "$PROFILE"
diff /tmp/retail360-smoke.txt /tmp/retail360-smoke-out.txt && echo "OK: contents match"

echo
echo "== cleanup =="
aws s3 rb "s3://$BUCKET" --force --profile "$PROFILE"
echo "Done."
