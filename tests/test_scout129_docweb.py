import pytest

from benchmarks.scripts import scout129_docweb as run


def test_route_and_full_context_reservation():
    assert sum(run.CAPS.values()) == 8_000_000_000
    assert run.ROUTE["only"] == ["cloudflare"]
    assert not run.ROUTE["allow_fallbacks"]
    assert run.ROUTE["zdr"] and run.ROUTE["require_parameters"]
    assert run.ROUTE["data_collection"] == "deny"
    assert run.ROUTER_RESERVE >= (1048576 * 150 + 32768 * 600) * 1.055
    for model, (inputs, outputs, cold, _, generated, reserve) in run.BOUNDS.items():
        assert inputs * cold + outputs * generated <= reserve, model


def test_frozen_inputs_match_and_never_downgrade():
    matrix = run.load(run.E / "matrix.json")
    for name, control in [("ocr-barney-ds", "ocr-barney-hydrogen"),
                          ("runtime-12-candidate-detector-4", "runtime-12-control-detector-4")]:
        candidate = matrix["cases"][name]
        assert candidate["image_digest"] == matrix["cases"][control]["image_digest"]
        assert candidate["reserve"] == run.ROUTER_RESERVE


def test_missing_or_wrong_served_identity_rejected():
    with pytest.raises(ValueError, match="served checkpoint unverified"):
        run.validate_router({"model": "deepseek/deepseek-v4.1-flash"}, {}, {})
