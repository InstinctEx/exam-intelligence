from __future__ import annotations

from exam_intelligence.models import PatternMetadata


def _pattern(
    identifier: str,
    name: str,
    recognition: str | None = None,
    methods: list[str] | None = None,
    prerequisites: list[str] | None = None,
    recipe: list[str] | None = None,
    traps: list[str] | None = None,
    why: str | None = None,
) -> PatternMetadata:
    return PatternMetadata(
        id=identifier,
        topic=identifier.split(".", 1)[0],
        name=name,
        recognition=recognition,
        preferred_methods=methods or [],
        prerequisites=prerequisites or [],
        why_method_works=why,
        recipe=recipe or [],
        common_traps=traps or [],
    )


def starter_patterns() -> list[PatternMetadata]:
    """Portable starter taxonomy. Projects can append course-specific patterns."""
    return [
        _pattern("sequences.rational_same_degree", "Rational sequence with equal degree", "P(n)/Q(n) with equal degree", ["leading_coefficients"]),
        _pattern("sequences.log_rational_same_degree", "Log of equal-degree rational sequence", "log((an+b)/(cn+d))", ["limit_laws"]),
        _pattern("sequences.polynomial_over_exponential", "Polynomial divided by exponential sequence", "n^k/a^n", ["growth_rates"]),
        _pattern("sequences.root_polynomial", "Root of a polynomial sequence"),
        _pattern("sequences.euler_limit", "Euler limit", "(1+a/n)^n"),
        _pattern("sequences.factorial_vs_exponential", "Factorial versus exponential", "n!/a^n"),
        _pattern("series.term_test_divergence", "Term test for divergence", methods=["term_test"]),
        _pattern("series.geometric", "Geometric series", "a r^n", ["geometric_series"]),
        _pattern("series.p_series", "p-series", "1/n^p", ["p_series_test"]),
        _pattern("series.comparison", "Direct comparison test", methods=["comparison_test"]),
        _pattern("series.limit_comparison", "Limit comparison test", methods=["limit_comparison"]),
        _pattern("series.ratio_test", "Ratio test", methods=["ratio_test"]),
        _pattern(
            "series.polynomial_over_exponential.ratio_test",
            "Polynomial divided by exponential series",
            "n^k/a^n where a > 1",
            ["ratio_test"],
            ["limits", "algebra"],
            [
                "Define the positive term a_n.",
                "Replace every n with n+1 to obtain a_(n+1).",
                "Compute |a_(n+1)/a_n| and simplify.",
                "Take the limit; L < 1 establishes absolute convergence.",
            ],
            ["Forgetting to invert the denominator term while forming the ratio."],
            "The exponential factor controls the consecutive-term ratio, whose limit is below one.",
        ),
        _pattern("series.factorial.ratio_test", "Factorial series", "factorials in the term", ["ratio_test"]),
        _pattern("series.alternating.leibniz", "Alternating series", "(-1)^n b_n", ["leibniz"]),
        _pattern("series.absolute_convergence", "Absolute convergence", methods=["absolute_convergence"]),
        _pattern("series.telescoping", "Telescoping series", methods=["telescoping"]),
        _pattern(
            "series.telescoping.partial_fractions",
            "Telescoping series by partial fractions",
            "1/[(n+a)(n+a+1)]",
            ["partial_fractions", "telescoping"],
            ["partial_fractions"],
            [
                "Decompose the term into consecutive reciprocal terms.",
                "Write the partial sum and cancel adjacent terms.",
                "Take the limit of the remaining boundary terms.",
            ],
            ["Summing before displaying which terms cancel."],
            "Partial fractions turn each term into a difference whose adjacent partial-sum terms cancel.",
        ),
        _pattern("power_series.ratio_test", "Power series ratio test", methods=["ratio_test"]),
        _pattern("power_series.radius", "Radius of convergence"),
        _pattern(
            "power_series.interval",
            "Interval of convergence",
            methods=["ratio_or_root_test", "endpoint_checks"],
            recipe=[
                "Use the ratio or root test to find the radius R.",
                "Translate |x-c|<R into the open convergence interval.",
                "Substitute each endpoint into the original series separately.",
                "State the final interval with the correct open or closed endpoints.",
            ],
            traps=["Including endpoints from the ratio test without checking them."],
        ),
        _pattern("power_series.endpoint_check", "Power-series endpoint checks"),
        _pattern("integral.basic_power", "Basic power integral", methods=["power_rule"]),
        _pattern("integral.rewrite_roots_as_powers", "Rewrite roots as powers"),
        _pattern("integral.substitution", "Integration by substitution", methods=["substitution"]),
        _pattern(
            "integral.partial_fractions",
            "Integration by partial fractions",
            methods=["partial_fractions"],
            recipe=[
                "Factor the denominator and check whether polynomial division is needed.",
                "Write the correct partial-fraction form for each factor.",
                "Solve for the coefficients.",
                "Integrate each simple term and apply bounds if present.",
            ],
            traps=["Ignoring a singularity inside a definite integration interval."],
        ),
        _pattern("integral.integration_by_parts", "Integration by parts", methods=["integration_by_parts"]),
        _pattern("integral.trigonometric_identity", "Trigonometric-identity integral"),
        _pattern(
            "integral.improper.infinity",
            "Improper integral at infinity",
            methods=["improper_limit"],
            recipe=[
                "Replace the infinite endpoint by a finite parameter b.",
                "Compute the proper integral up to b.",
                "Take the limit as b tends to infinity or minus infinity.",
                "A finite limit means convergence; otherwise state divergence.",
            ],
            traps=["Substituting infinity directly into an antiderivative."],
        ),
        _pattern("integral.improper.internal_singularity", "Improper integral with internal singularity"),
        _pattern("integral.improper.endpoint_singularity", "Improper integral with endpoint singularity"),
        _pattern(
            "taylor.derivatives",
            "Taylor polynomial from derivatives",
            methods=["successive_derivatives"],
            recipe=[
                "Compute derivatives through the requested order.",
                "Evaluate every derivative at the expansion center a.",
                "Insert them into Σ f^(k)(a)(x-a)^k/k!.",
                "Simplify only after all factorials and powers are in place.",
            ],
            traps=["Using x^k instead of (x-a)^k for a nonzero center."],
        ),
        _pattern("taylor.known_expansion", "Taylor polynomial from known expansion"),
        _pattern("maclaurin.derivatives", "Maclaurin polynomial from derivatives", methods=["successive_derivatives"]),
        _pattern("maclaurin.known_expansion", "Maclaurin polynomial from known expansion"),
        _pattern(
            "maclaurin.product_of_series",
            "Product of Maclaurin series",
            methods=["known_expansions", "series_multiplication"],
            recipe=[
                "Write the known Maclaurin series for each factor.",
                "Keep enough terms to reach the requested degree.",
                "Multiply and collect like powers.",
                "Discard all terms above the requested degree.",
            ],
            traps=["Truncating each factor too early before multiplying."],
        ),
        _pattern(
            "derivative.implicit",
            "Implicit derivative",
            methods=["implicit_differentiation"],
            recipe=[
                "Differentiate both sides with respect to x.",
                "Apply the chain rule to every term containing y.",
                "Collect all terms containing y' on one side.",
                "Factor and solve for y', then substitute the requested point.",
            ],
            traps=["Differentiating a y-term without multiplying by y'."],
        ),
        _pattern("derivative.dx_dy", "Derivative dx/dy"),
        _pattern("derivative.parametric", "Parametric derivative"),
        _pattern("derivative.parametric_tangent", "Parametric tangent"),
        _pattern("curve.parametric_to_cartesian", "Parametric to Cartesian curve"),
        _pattern("curve.orientation", "Curve orientation"),
        _pattern("curve.arc_length", "Curve arc length"),
        _pattern("laplace.basic", "Basic Laplace transform"),
        _pattern("laplace.inverse", "Inverse Laplace transform"),
        _pattern("unknown", "Unknown", methods=[]),
    ]


def known_pattern_ids(patterns: list[PatternMetadata] | None = None) -> set[str]:
    return {pattern.id for pattern in (patterns or starter_patterns())}
