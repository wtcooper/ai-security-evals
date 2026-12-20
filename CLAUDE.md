# Working in this repository

## Branch flow: no pull requests

The owner works from a phone and does not review pull requests, so do not open them.

1. Commit straight to `develop` and push: `git push origin HEAD:develop`.
2. Promote `develop` to `main` right after, which deploys the site:
   `git fetch origin develop main && git checkout -B promote origin/main && git merge --no-edit origin/develop`,
   run `python -m pytest pages/tests -q`, then `git push origin HEAD:main`.
3. If a push is rejected because the branch moved, pull or merge and push again. Never force-push.

Run the tests before each push. Only open a pull request if a direct push is refused, and
say so.
