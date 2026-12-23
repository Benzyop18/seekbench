# SeekBench

Compare how far a disk head moves when serving the same queue in different orders.
Requires Python 3.10+ and uses only the standard library.

    python seekbench.py 40 70 10 50
    python seekbench.py 40 70 10 50 --json

Use `-` in place of the queue to read whitespace-separated tracks from standard input.
The starting track stays on the command line. For example, in PowerShell:

    Get-Content queue.txt | python seekbench.py 40 - --summary

For long queues, add `--summary` to show only the ranked distances without the routes.

The first number is the starting track. The remaining numbers are requests in arrival order.
FCFS visits 40 → 70 → 10 → 50, moving 130 tracks. LOOK starts in the chosen direction
and reverses at the last pending request on that side. Both directions take 90 tracks here,
saving 40 tracks. The table ranks the routes by distance.

This model assumes all requests are available at the start. It measures movement, not elapsed time.
Use the JSON output for plotting or comparing batches.

Run the tests with `python -m unittest`.
