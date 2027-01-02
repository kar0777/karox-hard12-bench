You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

[Bug]: a pre-1980 skill file prevents a backup from being created

Set the modification time of a skill-pool file to 1975 and create a backup. The ZIP writer raises `ValueError: ZIP does not support timestamps before 1980`; the backup job removes its temporary archive. The original bytes can be stored successfully if the archive member timestamp is clamped to the ZIP range. I can contribute the localized change and a regression that opens the resulting signed backup and verifies both file contents and timestamps.
