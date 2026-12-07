# Synthetic repository context snapshot

This is a mock source snapshot for logical repo: references. It is not executable
product code or an inspected real repository. Output remains feed records only;
no storage operation or new public field is introduced.

## Mapper before the change

Hypothetical src/mapper/feed.py rejects any slot type other than feed before
calling the existing validate_feed helper. That helper rejects nonpositive feed
quantities. The proposed local diff changes routing only; water is skipped after
D1, and validate_feed still handles each retained feed slot.

## Test contract

Hypothetical tests/test_mapper.py covers these eight cases. Names correspond to
the mock E1 transcript; none was actually executed in this repository.

| Mock test | Expected behavior |
|---|---|
| test_feed_only | Positive feed quantity preserved. |
| test_mixed_event | Valid feed survives; reserved water omitted (AC1). |
| test_invalid_feed | Invalid feed rejected (AC2). |
| test_mixed_invalid_feed | Reserved water does not bypass invalid feed rejection (AC2). |
| test_water_only | No feed records emitted. |
| test_empty_event | Empty feed list emitted. |
| test_unsupported_slot | Unknown nonreserved slot rejected. |
| test_zero_feed | Zero quantity remains invalid. |
