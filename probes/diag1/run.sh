cd /testbed; git status --short | head -3
r() { echo "== $1"; (cd "$2" && timeout 300 python -m pytest -q -p no:cacheprovider $T 2>&1 | tail -${4:-14} | cut -c1-260); }
cp -r /testbed /tmp/copy; mkdir -p /tmp/snap && git checkout-index -a --prefix=/tmp/snap/
r "original in place" /testbed; r "original in place again" /testbed
r "original, full copy (.git, untracked)" /tmp/copy
r "original, snapshot files only" /tmp/snap
(export PYTHONPATH=/tmp/snap; r "original, snapshot with PYTHONPATH" /tmp/snap)
git apply --whitespace=nowarn /p/$C.diff; r "change in place" /testbed x 40; r "change in place again" /testbed
