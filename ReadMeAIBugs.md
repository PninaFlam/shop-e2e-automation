# Bugs Found in the AI-Generated Code

## 1. Hard-coded wait

**Problem:** The code uses a hard-coded wait. This is incorrect: sometimes it waits longer than necessary, and sometimes the wait is not long enough.

**Fix:** Replace it with a wait for a permanent element on the page to become enabled.

## 2. Locator is too generic

**Problem:** The `.button` locator is too generic. The site most likely contains many buttons.

**Fix:** Find a unique locator.

## 3. Search box is not verified

**Problem:** There is no check that the search box is ready to receive input.

**Fix:** Add such a check, and after entering the value, verify that it was actually entered.
