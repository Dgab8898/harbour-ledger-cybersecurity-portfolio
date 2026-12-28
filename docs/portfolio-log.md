# Personal verification and portfolio log

Complete this after your own rerun. The reference analysis was generated as a working starter with AI assistance. It is not evidence that you have personally run Wireshark, completed live network testing, published a repository or used ns-3. Keep records of your own contributions, corrections, questions and reproducible results.

## Environment

- Date:
- Operating system and version:
- Python version:
- AWK implementation:
- Wireshark version:
- Git version:
- GitHub repository URL (once created):
- Reference implementation changes made by me:

## Evidence checklist

- [ ] Opened baseline PCAP in Wireshark; recorded a complete handshake.
- [ ] Opened degraded PCAP; recorded one incomplete observed flow and confirmed the parser's flow key.
- [ ] Ran the Python packet analysis and checked output metrics.
- [ ] Ran both network models and AWK RTT calculations.
- [ ] Explained the 57.54 ms baseline using serialization and propagation.
- [ ] Verified automated tests in my environment.
- [ ] Wrote my own interpretation of the likely service risk and alternative explanations.
- [ ] Checked every screenshot and commit for secrets or private data.
- [ ] Uploaded to GitHub and verified rendered README and Actions run.
- [ ] Confirmed visibility and license choices.

## Record my results

| Evidence | My actual observation | Screenshot or file |
|---|---|---|
| Baseline handshake | | |
| Degraded handshake | | |
| Baseline RTT | | |
| Busy RTT | | |
| Five tests | | |
| CI run | | |

## My reflection

Write in your own words, based on what you actually observed.

1. What did the packet level findings show, and which alternative explanations did you consider?
2. Why does queueing increase RTT in this model, and why is this not equivalent to ns-3 or a real TCP measurement?
3. How does your accounting experience help translate availability and identity risks into business continuity and financial consequences?
4. What did you learn about data provenance, ethical scope and reproducibility?
5. What did you personally implement or modify? What should you improve next?

## Portfolio description after verification

Suggested starting wording to adapt only once you reproduce it: “I investigated a fictional accounting portal's network availability using synthetic TCP PCAPs, Python and Wireshark; evaluated modeled round-trip delays with Linux AWK; and documented preventative, detective and corrective controls, uncertainty and business impact. The project includes deterministic evidence, tested analysis and transparent limitations.” Add links to your actual repository and evidence; do not claim a real incident or a live attack.
