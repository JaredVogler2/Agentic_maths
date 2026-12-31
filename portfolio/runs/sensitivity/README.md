# Study 5 • How fragile is a component ranking?

Start with the [position sensitivity supplement](../supplement.pdf) and [main study](../paper.pdf). Both belong to Jared Vogler’s consecutive-system study. These AI-assisted results need independent review. See the [contribution record](../AUTHORSHIP.md).

## Result to try to break

Fix the two specified sites and the stated first-failure length for the fair independent model. Perturb the success probabilities in a box. The proposed new part is an asymptotic formula for the gap and the distance to a tie when any sites, only the other sites, or only the two sites may change. The three leading constants are in the ratio 1 to 1.5 to 3. The exchange formula explains why marginal importance and the change from swapping two parts can have opposite signs. The tiny effect is important to the interpretation. The first-length claim is in Note 7. This supplement only needs the specified pair and length.

Suggested checks include the coefficient of the first deviation term in equation (1), the contribution of a preceding working bit to (2), the diagonal of the Hessian and the Taylor bound under simultaneous changes. The case with the two sites fixed also tests how easily the preference between two placements can change when the other components vary.

## Two computations

From this folder run the following with Python 3.10 or later and assertions enabled. No data download or third-party Python package is needed. Allow a few minutes and several hundred MB of working memory for the largest case.

    python -I -S -B verify.py

The program compares exact results with the two transcripts. It also compares the raw derivatives on smaller systems and fingerprints of the complete integer vectors on larger systems. Both programs use success probabilities and positions numbered from one in the mathematics. The state program uses indices starting at zero internally.

- **radius.py** counts by cutting a string at forced working sites. A second count uses inclusion and exclusion. It computes the gradient, checks the signed gap for 32 through 127, verifies the geometric tail bound at 128 and proves the rational radius brackets for 33, 34, 40 and 64. The large-length argument is mathematical.
- **run_states.py** propagates survivor counts by the trailing failure length and computes conditional differences via a backwards pass. For run length 33 it also uses outward rounding of the transition probabilities on an integer grid, testing either side of all three proposed radii in the adverse direction. The smaller changes test one direction. The general lower bounds come from the uniform Taylor estimate.

The rounded values in the PDF are for communication. Equal-looking floating-point importance values do not certify a tie. Keep the integers or fractions through subtraction.

For an editable build, copy this folder and run pdflatex twice with -no-shell-escape on Position-sensitivity.tex. The figure sensitivity.pdf is included. To regenerate that figure, use Python with Matplotlib 3.10.8 and run plot_radii.py. The script uses integer data from radius.py. The checks above do not use Matplotlib.

## Prior work

- [Dylan Ireland, Eight conjectures on Birnbaum importances in linear consecutive-k-out-of-n systems](https://hexagonmath.org/pdf/2612.10494), Lemmas 5.1 and 5.3 and Section 7. The deviation series is prior work. See Note 7 of the main study for the precise position convention.
- [Zhu, Yao and Kuo on importance patterns](https://scispace.com/papers/patterns-of-the-birnbaum-importance-in-linear-consecutive-k-41i4m7rntm) and [Yao on the assignment problem](https://scispace.com/papers/birnbaum-importance-patterns-and-their-applications-in-the-27k09od7g8) concern the motivating orders.
- [Chang and Chen on joint structural importance](https://scispace.com/papers/joint-structural-importance-in-consecutive-k-systems-q5szu2a2mv) and [Eryilmaz on joint reliability importance](https://scispace.com/papers/joint-reliability-importance-in-linear-m-consecutive-k-out-24lfae5oed) already treat interactions. Joint importance and multilinearity are established.
- [Baraldi, Compare and Zio on ranking under uncertainty](https://scispace.com/papers/component-ranking-by-birnbaum-importance-in-presence-of-1m877ao3qu), [Meng on comparing importance](https://scispace.com/papers/comparing-birnbaum-importance-measure-of-system-components-750asp2a3v) and [Dui and Si on optimizing assignments](https://scispace.com/papers/component-importance-driven-reliability-optimization-for-4lhhxch3pi) are additional checks for the proposed lead.

Ireland's paper was inspected directly. The other entries in this list were screened through search results. No exhaustive priority determination is claimed.
