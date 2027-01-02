## What and why

<!-- The problem, then the change. Link the issue if there is one. -->

## How I checked it

<!-- Commands you ran, and one thing you tried that is not in the tests. -->

## Review checklist

Tick what applies. Write "n/a" next to anything that does not. Guide: docs/14-reviewing-prs.md

**Every change**
- [ ] Safe if it runs twice, stops halfway, or runs at the same time as another copy
- [ ] Failures are logged, and the user sees a true message
- [ ] A new test fails without this change
- [ ] No keys or personal data in code, logs or test files

**Prompt, model, tool or data changes**
- [ ] Eval results before and after, by category:
- [ ] No eval case was removed or made easier without a reason given here
- [ ] New tools have the least access that works, and check permissions in code
- [ ] Untrusted text cannot trigger an action without a check or an approval

**Documentation**
- [ ] Examples run, and new claims have a source
