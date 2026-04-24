#!/usr/bin/env python3
"""Capgen golden-output regression harness.

Runs ccpp_capgen on a fixture directory and unified-diffs each
generated `.F90` file against its checked-in counterpart under
`<fixture>/expected/`. Exits 0 iff every expected file matches its
freshly generated counterpart byte-for-byte.

Fixture conventions (no manifest needed):
  <fixture>/host.meta              host metadata; table_name -> host_name
  <fixture>/host.F90               Fortran host source
  <fixture>/<scheme>.meta          one per CCPP scheme
  <fixture>/<scheme>.F90           Fortran scheme source (if language=fortran)
  <fixture>/<scheme>.rs            Rust scheme source (if language=rust)
  <fixture>/suite.xml              suite definition
  <fixture>/expected/*.F90         golden cap output

PYTHONHASHSEED=0 is forced to defeat capgen's set-iteration non-
determinism in `scheme_list` etc. (pre-existing behavior unrelated
to Phase 1).

`datatable.xml` is intentionally NOT compared: it embeds absolute
paths and is dependency tracking metadata, not part of the cap
contract.

Use `--update` to (re)generate golden files in-place after a
deliberate cap output change. Always inspect the resulting diff
before committing the golden update.
"""

import argparse
import difflib
import os
import re
import shutil
import subprocess
import sys
import tempfile

_FRAMEWORK_ROOT = os.path.abspath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", ".."))
_CAPGEN = os.path.join(_FRAMEWORK_ROOT, "scripts", "ccpp_capgen.py")


def _read_host_name(host_meta):
    """Return the value of `name = ...` from the first
    [ccpp-table-properties] stanza in <host_meta>."""
    in_props = False
    with open(host_meta) as fh:
        for line in fh:
            stripped = line.strip()
            if re.match(r"\[\s*ccpp-table-properties\s*\]", stripped):
                in_props = True
                continue
            if in_props:
                m = re.match(r"name\s*=\s*(\S+)", stripped)
                if m:
                    return m.group(1)
    raise RuntimeError(
        "No host name found in {0} (need [ccpp-table-properties] "
        "name = <name>)".format(host_meta))


def _discover_inputs(fixture_dir):
    """Return (host_meta, host_name, scheme_metas, suite_xml)."""
    files = sorted(os.listdir(fixture_dir))
    host_meta = os.path.join(fixture_dir, "host.meta")
    if not os.path.isfile(host_meta):
        raise RuntimeError("Fixture {0} missing host.meta".format(fixture_dir))
    suite_xml = os.path.join(fixture_dir, "suite.xml")
    if not os.path.isfile(suite_xml):
        raise RuntimeError("Fixture {0} missing suite.xml".format(fixture_dir))
    scheme_metas = [
        os.path.join(fixture_dir, f) for f in files
        if f.endswith(".meta") and f != "host.meta"
    ]
    if not scheme_metas:
        raise RuntimeError("Fixture {0} has no scheme .meta files".format(fixture_dir))
    return host_meta, _read_host_name(host_meta), scheme_metas, suite_xml


def _run_capgen(fixture_dir, output_dir):
    host_meta, host_name, scheme_metas, suite_xml = _discover_inputs(fixture_dir)
    cmd = [
        sys.executable, _CAPGEN,
        "--host-files", host_meta,
        "--scheme-files", ",".join(scheme_metas),
        "--suites", suite_xml,
        "--kind-type", "kind_phys=REAL64",
        "--output-root", output_dir,
        "--host-name", host_name,
        "--force-overwrite",
    ]
    env = dict(os.environ)
    env["PYTHONHASHSEED"] = "0"
    proc = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(
            "capgen failed for fixture {0}\n--- stdout ---\n{1}"
            "\n--- stderr ---\n{2}".format(fixture_dir, proc.stdout, proc.stderr))


def _list_goldens(expected_dir):
    if not os.path.isdir(expected_dir):
        return []
    return sorted(f for f in os.listdir(expected_dir) if f.endswith(".F90"))


def _compare(fixture_dir, generated_dir):
    expected_dir = os.path.join(fixture_dir, "expected")
    goldens = _list_goldens(expected_dir)
    if not goldens:
        raise RuntimeError(
            "Fixture {0} has no expected/*.F90 golden files. "
            "Run with --update to populate.".format(fixture_dir))
    failures = []
    for fname in goldens:
        expected = os.path.join(expected_dir, fname)
        actual = os.path.join(generated_dir, fname)
        if not os.path.isfile(actual):
            failures.append("Generated output missing: {0}".format(fname))
            continue
        with open(expected) as fh:
            expected_lines = fh.readlines()
        with open(actual) as fh:
            actual_lines = fh.readlines()
        if expected_lines != actual_lines:
            diff = list(difflib.unified_diff(
                expected_lines, actual_lines,
                fromfile="expected/" + fname,
                tofile="generated/" + fname,
                lineterm=""))
            failures.append("\n".join(diff))
    return failures


def _update(fixture_dir, generated_dir):
    expected_dir = os.path.join(fixture_dir, "expected")
    os.makedirs(expected_dir, exist_ok=True)
    for fname in sorted(os.listdir(generated_dir)):
        if not fname.endswith(".F90"):
            continue
        shutil.copyfile(os.path.join(generated_dir, fname),
                        os.path.join(expected_dir, fname))
        print("updated: {0}".format(os.path.join("expected", fname)))


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fixture", help="fixture directory (relative or absolute)")
    ap.add_argument("--update", action="store_true",
                    help="rewrite golden files in <fixture>/expected/ "
                         "instead of comparing")
    args = ap.parse_args(argv)
    fixture_dir = os.path.abspath(args.fixture)
    if not os.path.isdir(fixture_dir):
        sys.stderr.write("Not a directory: {0}\n".format(fixture_dir))
        return 2
    with tempfile.TemporaryDirectory(prefix="capgen_golden_") as tmpdir:
        _run_capgen(fixture_dir, tmpdir)
        if args.update:
            _update(fixture_dir, tmpdir)
            return 0
        failures = _compare(fixture_dir, tmpdir)
        if failures:
            for f in failures:
                print(f)
            sys.stderr.write(
                "\nFAIL: {0} fixture mismatch(es) in {1}\n".format(
                    len(failures), fixture_dir))
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
