> **Status & Disclosure:** This manuscript was developed and drafted with substantial assistance from AI systems (including iterative proof drafting and adversarial checking). It has **not** been peer-reviewed or independently verified by human domain experts, and its mathematical correctness should be treated as unconfirmed until checked by specialists. While the accompanying finite-case verification scripts in `kalai_cascade_cert/` are deterministic, zero-dependency, and reproducible, the theoretical arguments linking them to the main theorem still await human expert review. Independent verification, critiques, and error reports via GitHub Issues are warmly welcomed.

# Kalai's Cascade Conjecture: Two Small-Excess Results

For every dimension $d\ge1$, the paper gives a proof of Kalai's cascade inequality for affinely spanning configurations of $n=d+4$ labelled points. This proof requires no computation.

For $(d,n)\in\{(3,8),(4,9)\}$, the proof uses two exact finite certificates. It does **not** cover the general $n=d+5$ case.

[Read the paper (PDF)](paper/kalai_cascade.pdf)

```text
paper/                   LaTeX source and compiled PDF
kalai_cascade_cert/       Verifiers, instructions, reference output, checksums
LICENSE                  MIT license (code)
LICENSE-CC-BY-4.0         CC BY 4.0 license (papers and documentation)
```

## Reproduce the certificates

Run from the repository root:

```sh
cd kalai_cascade_cert && python verify_all.py
```

For an isolated run and checksum verification, run from `kalai_cascade_cert/`:

```sh
python -E -s -S -B verify_all.py
sha256sum -c SHA256SUMS.txt
```

Use Python 3.10+ (standard library only; no floating-point calculations in the verifiers). The reference run took about 2.3 seconds. Expect **140/140** and **410/410** valid five-cycle layouts to pass, with at least **2** and **4** strict splits, respectively. No induced nine-cycle survives for $K\le9$; no ten-vertex path survives for $K=8,9$. The verifier prints the exact seven-mark path witness. Counts and witness are deterministic; see [the reference output](kalai_cascade_cert/expected_output.txt). The manifest's own digest is printed in the paper.

To cite this draft, give the paper title, repository URL, and exact commit hash.

## License

All source code and verification scripts are licensed under the [MIT License](LICENSE). All manuscripts (including their LaTeX sources), proofs, notes, and documentation are licensed under the [Creative Commons Attribution 4.0 International License (CC BY 4.0)](LICENSE-CC-BY-4.0).

When reusing a manuscript, credit it using its title and the repository URL at the cited commit, and indicate whether changes were made.
