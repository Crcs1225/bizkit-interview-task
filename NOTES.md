# Notes

## One fix explained

The double-booking bug was caused by the overlap check only testing whether the new booking's start date fell inside an existing booking. That missed cases where the new booking started before an existing booking but still overlapped it. I fixed this by using the standard inclusive overlap check: one range overlaps another when each range starts on or before the other range ends.

## Failure example

Original code wrongly allowed Canon DSLR Camera from 2026-01-08 to 2026-01-12, even though it overlaps the existing 2026-01-10 to 2026-01-15 booking.

## AI use

I used AI to help inspect the task requirements, identify likely bug locations, and draft the fix plan. I checked the output by reading the actual code, running automated regression tests, and confirming the backend responses and frontend total matched the business rules.
