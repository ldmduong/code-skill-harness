# Review Checklist

Select the checks that apply to the change.

- [ ] Identify the candidate, intended behavior, and affected paths.
- [ ] Trace the changed behavior through its callers, including important failure paths and relevant existing data.
- [ ] Match the tests to the behavior they should protect. Flag important coverage gaps with the case that is missing.
- [ ] Check affected boundaries for access control, compatibility, and work that grows with input size.
- [ ] Check whether new dependencies or structure earn their cost and fit the repository's conventions.
- [ ] Confirm findings against the reviewed snapshot. Separate observations, uncertainty, and checks that could not run.


