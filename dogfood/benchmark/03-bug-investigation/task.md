# Task: Root Cause Analysis & Fix

Based on the bug report provided, perform the following:

1. **Root Cause** — Explain exactly why the race condition occurs (be specific about timing)
2. **Why Previous Fixes Failed** — Explain why each attempted fix didn't work
3. **Solution Design** — Provide a complete fix that handles:
   - Race condition elimination
   - Database-level protection
   - Application-level handling
4. **Implementation** — Provide the actual code changes:
   - SQL schema changes (if any)
   - Python code changes (before/after)
   - New error handling
5. **Testing** — How to verify the fix works under concurrent load
6. **Trade-offs** — What are the performance implications of your solution?

Be precise. Reference the exact code and logs that demonstrate the issue.
