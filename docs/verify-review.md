# Verify a code review

The kit includes a small calculator with a known fault. Ten bags at $20 each qualify for 10% off. The correct total is **$180**. The first version charges $200. The second fixes it.

Run these blocks one at a time in the same Terminal window, from the kit folder. Leave the Mac’s temporary folder setting (`TMPDIR`) at its default. The handoff rejects review copies under `/tmp`.

```sh
sample=$(mktemp -d)
python3 .agents/handoff/planted_fault.py make "$sample/broken"
python3 .agents/handoff/planted_fault.py make "$sample/fixed" fixed
(cd "$sample/broken" && python3 -B test_price.py)
```

Expect one failure out of three, at ten bags. The command exits with code 1.

```sh
(cd "$sample/fixed" && python3 -B test_price.py)
```

All three tests should pass, with exit code 0. Each version prints a short code labelled RECEIPT. Keep both receipts to compare with the run logs.

For an independent review, create two copies of the broken example.

```sh
python3 .agents/review/scratch.py make "$sample/broken"
python3 .agents/review/scratch.py make "$sample/broken"
```

Check that the paths differ and the version codes match. Keep both copies aside. [Run the separate Python test](#run-the-same-python-test-from-either-tool) before handing either copy to a reviewer. If the test can’t run, mark it open and explain why.

## Run the same Python test from either tool

With the Codex command line tool installed on a Mac, either lead can run the test separately without calling an AI model. Use a trusted, self-contained Python test in the top level of the sample folder.

Make a third copy for this run. Replace COPY and CODE below with the new path and its version code. Confirm the code matches the two review copies first.

```sh
python3 .agents/review/scratch.py make "$sample/broken"
```

```sh
python3 .agents/review/python_check.py "COPY" CODE test_price.py
```

Expect exit 1 for the broken example. Exit 2 means the check is still open. The helper checks the version and Mac restrictions and allows 30 seconds for the test.

### Send the evidence with the copies

1. Give the fresh reviewer the first copy, the version code and the separate test result. Ask whether the price for ten bags matches the offer in the sample README.
2. Once that review is complete, give the other AI the second copy and the same test evidence. Follow the [handoff instructions](../System/Handoffs/README.md). Attribute the separate test to the tool that ran it.
3. Verify each copy against the original using the command below. If the original changed, check the affected work again.

```sh
python3 .agents/review/scratch.py verify "COPY"
```

Repeat the sequence with `"$sample/fixed"` and new copies. Expect exit 0. Check any claimed test run against its command, exit code and receipt. A reviewer that only read the code should say so. [See the Mac trial results](review.md).
