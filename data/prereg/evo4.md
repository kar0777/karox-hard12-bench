# Pre-registration: evo4 - the middle way: one small test file (written 2026-12-29, 07:12, before any run of it)

**Why.** evo3's `lean` leaves finished projects without tests. A project without tests is a loss for whoever goes on with it, so the saving of `lean` is not free as it stands.
**Arm.** `lean2` = dev13 = dev12 but for the branch "the project has no tests and the task asks for none": instead of "do not build a suite: run the program itself on a few inputs that cover what was asked" it says
"leave one small test file with the main cases of what was asked, extend it when a later request adds behaviour, and for the rest run the program itself on a few inputs."
**Tasks.** d10_w12 and d11_w9, one attempt, compared with the runs of `kh` and `lean` there (another hour, same lane: tokens count, not seconds).
**Rule.** `lean2` takes the place of `lean` for conversations if over both tasks its output is at most 0.85 of `kh` (246,791 tokens together, so at most 209,772), it leaves a test file in both projects, and it fails
no more than 2 cases more than `kh`. Otherwise it is dropped and the choice between `kh` and `lean` stands. Two seen tasks are a hint only.
